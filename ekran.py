"""Sonucu tarayıcıda görsel bir ekranla gösterir.

Kullanım:
    py ekran.py                 → örnek veriyle (ornek/stok.xlsx)
    py ekran.py dosyam.xlsx     → kendi Excel dosyanızla

Hesap main.py ile aynıdır. Bu dosya sonucu bir HTML sayfasına yazar, Excel raporunu da üretir
ve sayfayı tarayıcıda açar. Sayfanın görünümü ekran_sablon.html dosyasındadır.
"""
import json
import sys
import webbrowser
from datetime import date
from pathlib import Path

from main import KLASOR, hesapla
from stok_tahmin.siparis import tedarikciye_gore_grupla
from stok_tahmin.tahmin import YONTEMLER, dogru_bul, geri_test_hatasi
from stok_tahmin.veri import excel_oku, siparis_excel_yaz


def ekran_verisi(girdi):
    """Ekranın ihtiyaç duyduğu her şeyi tek sözlükte toplar."""
    urunler, satislar = excel_oku(girdi)
    satirlar = hesapla(urunler, satislar)
    for s in satirlar:
        gecmis = satislar.get(s["kod"], [])
        a, b = dogru_bul(gecmis)
        s["gecmis"] = gecmis                          # haftalık satışlar (grafik için)
        s["dogru"] = {"a": a, "b": b}                 # regresyon doğrusu y = a + b*x
        s["hatalar"] = {ad: geri_test_hatasi(gecmis, yontem) for ad, yontem in YONTEMLER.items()}
    gruplar = tedarikciye_gore_grupla(satirlar)
    return satirlar, gruplar, {
        "dosya": girdi.name,
        "tarih": date.today().strftime("%d.%m.%Y"),
        "urunler": satirlar,
        "gruplar": {t: [{"ad": s["ad"], "siparis": s["siparis"], "koli": s["koli_adedi"]} for s in liste]
                    for t, liste in gruplar.items()},
    }


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")      # Windows terminalinde Türkçe harfler bozulmasın
    girdi = Path(argv[1]) if len(argv) > 1 else KLASOR / "ornek" / "stok.xlsx"
    if not girdi.exists():
        print(f"Dosya bulunamadı: {girdi}")
        return 1
    satirlar, gruplar, veri = ekran_verisi(girdi)
    siparis_excel_yaz(girdi.with_name("siparis_taslagi.xlsx"), satirlar, gruplar)

    sablon = (KLASOR / "ekran_sablon.html").read_text(encoding="utf-8")
    json_metin = json.dumps(veri, ensure_ascii=False).replace("</", "<\\/")
    sayfa = girdi.with_name("ekran.html")
    sayfa.write_text(sablon.replace("/*VERI*/null", json_metin), encoding="utf-8")

    print(f"Ekran hazır: {sayfa}")
    webbrowser.open(sayfa.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
