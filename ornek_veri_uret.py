"""Deneme için örnek bir hırdavat dükkânı Excel'i üretir: ornek/stok.xlsx

Veriler uydurmadır (gerçek bir firmaya ait değildir). random.seed sabit olduğu için
her çalıştırmada aynı dosya çıkar, böylece sonuçlar tekrar edilebilir.
"""
import random
from pathlib import Path

from openpyxl import Workbook

# (kod, ad, stok, alt sınır, tedarikçi, koli adedi, haftalık ortalama satış, haftalık eğilim)
URUNLER = [
    ("M006", "6 mm matkap ucu",        12, 10, "Anadolu Hırdavat", 5,  9, 0.0),
    ("K115", "115 mm kesme taşı",       0, 15, "Marmara Tedarik",  25, 18, 0.5),
    ("D008", "8 mm dübel (100'lü)",    50, 30, "Anadolu Hırdavat", 10, 40, 0.0),
    ("V040", "4x40 vida (200'lü)",     80, 25, "Anadolu Hırdavat", 10, 20, -0.8),
    ("S010", "Silikon (beyaz)",        35, 20, "Marmara Tedarik",  12, 12, 1.2),
    ("B250", "Boya fırçası 2,5\"",      60, 15, "Ege Boya",         6,  8, 0.0),
    ("R050", "Rulo bant 50 mm",        14, 12, "Ege Boya",         24, 10, 0.3),
    ("E200", "Eldiven (iş, L)",       120, 40, "Marmara Tedarik",  20, 25, -0.5),
]
HAFTA_SAYISI = 12


def uret(yol):
    random.seed(42)
    kitap = Workbook()
    stok = kitap.active
    stok.title = "Stok"
    stok.append(["urun_kodu", "urun_adi", "stok", "alt_sinir", "tedarikci", "koli_adedi"])
    satis = kitap.create_sheet("Satislar")
    satis.append(["hafta", "urun_kodu", "adet"])
    for kod, ad, adet, alt, tedarikci, koli, ortalama, egilim in URUNLER:
        stok.append([kod, ad, adet, alt, tedarikci, koli])
        for hafta in range(1, HAFTA_SAYISI + 1):
            beklenen = ortalama + egilim * (hafta - HAFTA_SAYISI / 2)
            gurultu = random.gauss(0, max(1.0, ortalama * 0.15))   # gerçek hayattaki dalgalanma
            satis.append([hafta, kod, max(0, round(beklenen + gurultu))])
    yol.parent.mkdir(exist_ok=True)
    kitap.save(yol)
    print(f"Örnek veri yazıldı: {yol}")


if __name__ == "__main__":
    uret(Path(__file__).parent / "ornek" / "stok.xlsx")
