"""Programın giriş noktası.

Kullanım:
    python main.py                      → örnek veriyle çalışır (ornek/stok.xlsx)
    python main.py dosyam.xlsx          → kendi Excel dosyanızla çalışır
    python main.py dosyam.xlsx cikti.xlsx
"""
import sys
from pathlib import Path

from stok_tahmin.siparis import durum, siparis_miktari, tedarikciye_gore_grupla
from stok_tahmin.tahmin import en_iyi_tahmin
from stok_tahmin.veri import excel_oku, siparis_excel_yaz

KLASOR = Path(__file__).parent


def hesapla(urunler, satislar):
    """Her ürün için tahmin, durum ve sipariş miktarını hesaplar."""
    satirlar = []
    for kod, urun in urunler.items():
        gecmis = satislar.get(kod, [])
        tahmin, yontem, hata = en_iyi_tahmin(gecmis)
        satirlar.append({
            **urun,
            "tahmin": tahmin,
            "yontem": yontem,
            "hata": hata,
            "durum": durum(urun["stok"], tahmin, urun["alt_sinir"]),
            "siparis": siparis_miktari(urun["stok"], tahmin, urun["alt_sinir"], urun["koli_adedi"]),
        })
    # En acil ürün en üstte: önce durum, sonra sipariş miktarı
    oncelik = {"TÜKENDİ": 0, "KRİTİK": 1, "AZALIYOR": 2, "YETERLİ": 3}
    satirlar.sort(key=lambda s: (oncelik[s["durum"]], -s["siparis"]))
    return satirlar


def ekrana_yaz(satirlar, gruplar):
    print(f"\n{'Ürün':<26}{'Stok':>6}{'Tahmin':>8}  {'Yöntem':<20}{'Durum':<10}{'Sipariş':>8}")
    print("-" * 80)
    for s in satirlar:
        print(f"{s['ad'][:25]:<26}{s['stok']:>6}{s['tahmin']:>8.1f}  {s['yontem']:<20}{s['durum']:<10}{s['siparis']:>8}")
    print("\nSİPARİŞ TASLAĞI (tedarikçi başına)")
    if not gruplar:
        print("  Bu hafta sipariş gerekmiyor.")
    for tedarikci, liste in gruplar.items():
        print(f"\n  {tedarikci}")
        for s in liste:
            print(f"    - {s['ad']}: {s['siparis']} adet")


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")      # Windows terminalinde Türkçe harfler bozulmasın
    girdi = Path(argv[1]) if len(argv) > 1 else KLASOR / "ornek" / "stok.xlsx"
    cikti = Path(argv[2]) if len(argv) > 2 else girdi.with_name("siparis_taslagi.xlsx")
    if not girdi.exists():
        print(f"Dosya bulunamadı: {girdi}\nÖrnek veri için önce: python ornek_veri_uret.py")
        return 1
    try:
        urunler, satislar = excel_oku(girdi)
    except ValueError as hata:
        print(f"Excel okunamadı: {hata}")
        return 1
    satirlar = hesapla(urunler, satislar)
    gruplar = tedarikciye_gore_grupla(satirlar)
    ekrana_yaz(satirlar, gruplar)
    siparis_excel_yaz(cikti, satirlar, gruplar)
    print(f"\nExcel raporu yazıldı: {cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
