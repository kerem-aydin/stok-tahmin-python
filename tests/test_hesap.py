"""Hesapların doğru çalıştığını gösteren testler.  Çalıştırma: python -m unittest"""
import tempfile
import unittest
from pathlib import Path

from main import hesapla
from ornek_veri_uret import uret
from stok_tahmin.siparis import durum, siparis_miktari, tedarikciye_gore_grupla
from stok_tahmin.tahmin import (dogru_bul, dogrusal_tahmin, en_iyi_tahmin,
                                geri_test_hatasi, hareketli_ortalama)
from stok_tahmin.veri import excel_oku, siparis_excel_yaz


class TahminTesti(unittest.TestCase):
    def test_hareketli_ortalama_son_dort_hafta(self):
        self.assertEqual(hareketli_ortalama([100, 1, 2, 3, 4]), 2.5)

    def test_duz_dogruyu_tam_bulur(self):
        a, b = dogru_bul([10, 12, 14, 16])          # her hafta 2 artıyor
        self.assertAlmostEqual(a, 10)
        self.assertAlmostEqual(b, 2)
        self.assertAlmostEqual(dogrusal_tahmin([10, 12, 14, 16]), 18)

    def test_tahmin_eksi_olmaz(self):
        self.assertEqual(dogrusal_tahmin([9, 6, 3, 0]), 0)

    def test_artan_satista_regresyon_secilir(self):
        tahmin, yontem, hata = en_iyi_tahmin([10, 12, 14, 16, 18, 20, 22, 24])
        self.assertEqual(yontem, "doğrusal regresyon")
        self.assertAlmostEqual(tahmin, 26)
        self.assertAlmostEqual(hata, 0)

    def test_geri_test_hatasi(self):
        # sabit satışta hareketli ortalama hiç yanılmaz
        self.assertEqual(geri_test_hatasi([5] * 8, hareketli_ortalama), 0)

    def test_az_veri(self):
        self.assertEqual(en_iyi_tahmin([])[0], 0)
        self.assertEqual(en_iyi_tahmin([7])[0], 7)


class SiparisTesti(unittest.TestCase):
    def test_koliye_yuvarlar(self):
        self.assertEqual(siparis_miktari(stok=12, tahmin=9, alt_sinir=10, koli_adedi=5), 10)

    def test_yeterli_stokta_siparis_yok(self):
        self.assertEqual(siparis_miktari(stok=100, tahmin=9, alt_sinir=10), 0)

    def test_durumlar(self):
        self.assertEqual(durum(0, 5, 10), "TÜKENDİ")
        self.assertEqual(durum(8, 5, 10), "KRİTİK")
        self.assertEqual(durum(12, 5, 10), "AZALIYOR")
        self.assertEqual(durum(50, 5, 10), "YETERLİ")

    def test_tedarikci_gruplama(self):
        satirlar = [{"tedarikci": "A", "siparis": 5}, {"tedarikci": "B", "siparis": 0},
                    {"tedarikci": "A", "siparis": 3}]
        gruplar = tedarikciye_gore_grupla(satirlar)
        self.assertEqual(list(gruplar), ["A"])
        self.assertEqual(len(gruplar["A"]), 2)


class UcanUcaTest(unittest.TestCase):
    def test_ornek_excel_okunur_ve_rapor_yazilir(self):
        with tempfile.TemporaryDirectory() as klasor:
            girdi, cikti = Path(klasor) / "stok.xlsx", Path(klasor) / "siparis.xlsx"
            uret(girdi)
            urunler, satislar = excel_oku(girdi)
            self.assertEqual(len(urunler), 8)
            self.assertTrue(all(len(s) == 12 for s in satislar.values()))
            satirlar = hesapla(urunler, satislar)
            self.assertEqual(satirlar[0]["durum"], "TÜKENDİ")     # kesme taşı en üstte
            siparis_excel_yaz(cikti, satirlar, tedarikciye_gore_grupla(satirlar))
            self.assertTrue(cikti.exists())


if __name__ == "__main__":
    unittest.main()
