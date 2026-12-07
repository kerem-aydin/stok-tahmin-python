"""Gelecek haftanın satışını tahmin eden iki yöntem ve hangisinin daha iyi olduğunu ölçen geri test.

Fikir: Geçmiş haftalık satışlara bakıp gelecek haftayı tahmin ediyoruz.
1. Hareketli ortalama: son birkaç haftanın ortalaması. Basit ve sakin.
2. Doğrusal regresyon: satışlara en iyi uyan doğruyu (y = a + b*x) bulur.
   Satış artıyor ya da azalıyorsa bu eğilimi yakalar.
Her ürün için ikisini de son haftalarda deneriz; hatası küçük olanı seçeriz.
"""


def hareketli_ortalama(satislar, pencere=4):
    """Son `pencere` haftanın ortalamasını döndürür."""
    if not satislar:
        return 0.0
    son = satislar[-pencere:]
    return sum(son) / len(son)


def dogru_bul(satislar):
    """En küçük kareler yöntemiyle y = a + b*x doğrusunu bulur, (a, b) döndürür.

    x hafta numarasıdır (0, 1, 2, ...), y o haftanın satışıdır.
    b = eğim: her hafta satış ortalama kaç adet artıyor (eksi ise azalıyor).
    Formül:  b = Σ(x - x̄)(y - ȳ) / Σ(x - x̄)²,   a = ȳ - b * x̄
    """
    n = len(satislar)
    if n == 0:
        return 0.0, 0.0
    if n == 1:
        return float(satislar[0]), 0.0
    x_ort = (n - 1) / 2                      # 0..n-1 sayılarının ortalaması
    y_ort = sum(satislar) / n
    pay = sum((x - x_ort) * (y - y_ort) for x, y in enumerate(satislar))
    payda = sum((x - x_ort) ** 2 for x in range(n))
    b = pay / payda
    a = y_ort - b * x_ort
    return a, b


def dogrusal_tahmin(satislar):
    """Bulunan doğruyu bir sonraki haftaya (x = n) uzatır. Satış eksi olamaz."""
    a, b = dogru_bul(satislar)
    return max(0.0, a + b * len(satislar))


YONTEMLER = {
    "hareketli ortalama": hareketli_ortalama,
    "doğrusal regresyon": dogrusal_tahmin,
}


def geri_test_hatasi(satislar, yontem, test_hafta=4):
    """Yöntemi geçmişte dener: her test haftasını, ondan önceki haftalarla tahmin eder.

    Ortalama mutlak hatayı (MAE) döndürür: tahmin gerçekten ortalama kaç adet saptı.
    """
    test_hafta = min(test_hafta, len(satislar) - 2)
    if test_hafta < 1:
        return None
    hatalar = []
    for i in range(len(satislar) - test_hafta, len(satislar)):
        tahmin = yontem(satislar[:i])
        hatalar.append(abs(tahmin - satislar[i]))
    return sum(hatalar) / len(hatalar)


def en_iyi_tahmin(satislar):
    """Geri testte hatası en küçük yöntemi seçer.

    Döndürür: (tahmin, yöntem adı, hata). Veri azsa hareketli ortalamaya düşer.
    """
    sonuclar = []
    for ad, yontem in YONTEMLER.items():
        hata = geri_test_hatasi(satislar, yontem)
        if hata is not None:
            sonuclar.append((hata, ad, yontem))
    if not sonuclar:
        return hareketli_ortalama(satislar), "hareketli ortalama", None
    hata, ad, yontem = min(sonuclar, key=lambda s: s[0])
    return yontem(satislar), ad, hata
