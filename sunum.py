"""Yalnızca projenin ürettiği kurgusal Excel verisiyle çevrimdışı sunum hazırla."""
import argparse
import base64
import json
import sys
import webbrowser
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from ekran import ekran_verisi
from ornek_veri_uret import uret
from stok_tahmin.veri import siparis_excel_yaz

KOK = Path(__file__).resolve().parent
KAYNAK = KOK / "sunum_kaynak"


def sunum_olustur():
    # Diskteki ornek/stok.xlsx sonradan değiştirilmiş olsa da yayıma girmesin.
    with TemporaryDirectory() as klasor:
        girdi = Path(klasor) / "stok.xlsx"
        uret(girdi)
        satirlar, gruplar, veri = ekran_verisi(girdi)

    rapor = BytesIO()
    siparis_excel_yaz(rapor, satirlar, gruplar)
    veri["excel"] = base64.b64encode(rapor.getvalue()).decode("ascii")
    veri["haftalik"] = [sum(hafta) for hafta in zip(*(s["gecmis"] for s in satirlar))]
    veri["toplam_tahmin"] = sum(s["tahmin"] for s in satirlar)
    veri["toplam_siparis"] = sum(s["siparis"] for s in satirlar)

    def oku(ad):
        return (KAYNAK / ad).read_text(encoding="utf-8")

    html = (oku("sayfa.html")
            .replace("/*STIL*/", oku("stil.css"))
            .replace("<!--URUNLER-->", oku("urunler.svg"))
            .replace("/*UYGULAMA*/", oku("sunum.js"))
            .replace("/*VERI*/null", json.dumps(veri, ensure_ascii=False, allow_nan=False)
                     .replace("<", "\\u003c")))
    hedef = KOK / "sunum.html"
    hedef.write_text(html, encoding="utf-8")
    return hedef


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", action="store_true", help="Tarayıcı açmadan sunum.html üret")
    secim = parser.parse_args()
    sayfa = sunum_olustur()
    print(f"Sunum hazır: {sayfa}")
    if not secim.html and not webbrowser.open(sayfa.as_uri()):
        print("Tarayıcı açılamadı. Yukarıdaki HTML dosyasını açabilirsiniz.")
        return 1
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
