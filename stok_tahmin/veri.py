"""Excel dosyasını okur ve yazar (openpyxl kütüphanesi ile).

Girdi dosyasında iki sayfa olmalı:
  Stok     : urun_kodu | urun_adi | stok | alt_sinir | tedarikci | koli_adedi
  Satislar : hafta | urun_kodu | adet      (her satır: bir ürünün bir haftalık satışı)
"""
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

STOK_SUTUNLARI = ["urun_kodu", "urun_adi", "stok", "alt_sinir", "tedarikci", "koli_adedi"]
SATIS_SUTUNLARI = ["hafta", "urun_kodu", "adet"]


def _sayfa_oku(kitap, ad, sutunlar):
    if ad not in kitap.sheetnames:
        raise ValueError(f"Excel'de '{ad}' sayfası yok. Olması gereken sayfalar: Stok, Satislar")
    satirlar = list(kitap[ad].iter_rows(values_only=True))
    baslik = [str(h).strip() if h is not None else "" for h in satirlar[0]]
    eksik = [s for s in sutunlar if s not in baslik]
    if eksik:
        raise ValueError(f"'{ad}' sayfasında eksik sütun: {', '.join(eksik)}")
    kayitlar = []
    for satir in satirlar[1:]:
        if all(h is None for h in satir):
            continue                                  # boş satırı atla
        kayitlar.append(dict(zip(baslik, satir)))
    return kayitlar


def excel_oku(yol):
    """(urunler, satislar) döndürür.

    urunler : ürün koduna göre sözlük
    satislar: ürün koduna göre, haftaya göre sıralı satış adetleri listesi
    """
    kitap = load_workbook(yol, data_only=True)
    urunler = {}
    for k in _sayfa_oku(kitap, "Stok", STOK_SUTUNLARI):
        kod = str(k["urun_kodu"])
        urunler[kod] = {
            "kod": kod,
            "ad": str(k["urun_adi"]),
            "stok": int(k["stok"] or 0),
            "alt_sinir": int(k["alt_sinir"] or 0),
            "tedarikci": str(k["tedarikci"] or "Belirtilmemiş"),
            "koli_adedi": int(k["koli_adedi"] or 1),
        }
    haftalik = {}
    for k in _sayfa_oku(kitap, "Satislar", SATIS_SUTUNLARI):
        haftalik.setdefault(str(k["urun_kodu"]), []).append((int(k["hafta"]), int(k["adet"] or 0)))
    satislar = {kod: [adet for _, adet in sorted(liste)] for kod, liste in haftalik.items()}
    return urunler, satislar


def siparis_excel_yaz(yol, satirlar, gruplar):
    """İki sayfalı çıktı: tüm ürünlerin raporu + tedarikçi başına sipariş taslağı."""
    kitap = Workbook()
    rapor = kitap.active
    rapor.title = "Rapor"
    rapor.append(["Ürün kodu", "Ürün", "Stok", "Alt sınır", "Gelecek hafta tahmini",
                  "Yöntem", "Durum", "Sipariş"])
    renk = {"TÜKENDİ": "F4CCCC", "KRİTİK": "FCE5CD", "AZALIYOR": "FFF2CC", "YETERLİ": "D9EAD3"}
    for s in satirlar:
        rapor.append([s["kod"], s["ad"], s["stok"], s["alt_sinir"], round(s["tahmin"], 1),
                      s["yontem"], s["durum"], s["siparis"]])
        rapor.cell(rapor.max_row, 7).fill = PatternFill("solid", fgColor=renk[s["durum"]])
    for hucre in rapor[1]:
        hucre.font = Font(bold=True)

    taslak = kitap.create_sheet("Siparis taslagi")
    for tedarikci, liste in gruplar.items():
        taslak.append([f"Tedarikçi: {tedarikci}"])
        taslak.cell(taslak.max_row, 1).font = Font(bold=True)
        taslak.append(["Ürün kodu", "Ürün", "Adet"])
        for s in liste:
            taslak.append([s["kod"], s["ad"], s["siparis"]])
        taslak.append([])
    for sayfa in (rapor, taslak):
        for sutun in "ABCDEFGH":
            sayfa.column_dimensions[sutun].width = 22
    kitap.save(yol)
