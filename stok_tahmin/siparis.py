"""Tahmine göre hangi üründen kaç adet sipariş verileceğini hesaplar."""
import math


def siparis_miktari(stok, tahmin, alt_sinir, koli_adedi=1):
    """Gelecek hafta satıldıktan sonra stok alt sınırın altına düşecekse eksik kadar sipariş.

    gerekli = tahmin + alt_sinir - stok
    Tedarikçi koli ile sattığı için sonuç koli adedine yukarı yuvarlanır.
    Örnek: stok 12, tahmin 9, alt sınır 10 → gerekli 7; koli 5'li ise 10 adet.
    """
    gerekli = tahmin + alt_sinir - stok
    if gerekli <= 0:
        return 0
    koli_adedi = max(1, int(koli_adedi))
    return math.ceil(gerekli / koli_adedi) * koli_adedi


def durum(stok, tahmin, alt_sinir):
    """Ürünün durumunu tek kelimeyle söyler (rapordaki renk için)."""
    if stok <= 0:
        return "TÜKENDİ"
    if stok < alt_sinir:
        return "KRİTİK"
    if stok - tahmin < alt_sinir:
        return "AZALIYOR"
    return "YETERLİ"


def tedarikciye_gore_grupla(satirlar):
    """Sipariş satırlarını tedarikçi adına göre sözlükte toplar.

    Her tedarikçiye tek sipariş listesi gider; sipariş miktarı 0 olanlar atlanır.
    """
    gruplar = {}
    for satir in satirlar:
        if satir["siparis"] > 0:
            gruplar.setdefault(satir["tedarikci"], []).append(satir)
    return gruplar
