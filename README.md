# Stok Tahmini

Programlamaya Giriş dersi proje ödevi · Kerem Aydın · Sakarya Üniversitesi

Bir dükkânın ya da deponun Excel'deki stok listesini ve haftalık satışlarını okur. Her ürün için gelecek haftanın satışını tahmin eder, hangi ürünün azaldığını bulur ve tedarikçi başına bir sipariş taslağı çıkarır.

Neden bu konu: Küçük ve orta ölçekli firmalarda stok çoğu zaman Excel'de tutulur ve "hangi üründen ne kadar sipariş verelim" sorusu her hafta elle cevaplanır. Bu proje o kararı veriden çıkarmayı deniyor.

## Ne yapar

1. `Stok` ve `Satislar` sayfaları olan bir Excel dosyasını okur.
2. Her ürün için iki tahmin yöntemini geçmiş verinin son 4 haftasında dener, hatası küçük olanı seçer:
   - **Hareketli ortalama:** son 4 haftanın ortalaması.
   - **Doğrusal regresyon:** satışlara en küçük kareler yöntemiyle `y = a + b·x` doğrusu oturtur ve bir sonraki haftaya uzatır. Satışı artan ya da azalan ürünü yakalar.
3. Sipariş miktarını hesaplar: `tahmin + alt sınır − stok`. Sonuç tedarikçinin koli adedine yukarı yuvarlanır.
4. Ürünleri aciliyetine göre sıralar (TÜKENDİ, KRİTİK, AZALIYOR, YETERLİ). Sonucu ekrana ve renkli bir Excel raporuna yazar. Raporun ikinci sayfası tedarikçi başına sipariş taslağıdır.

## Nasıl çalıştırılır

Python 3.10 ya da üstü gerekir.

```bash
pip install -r requirements.txt
python ornek_veri_uret.py        # ornek/stok.xlsx dosyasını üretir (uydurma veri)
python main.py                   # örnek veriyle çalışır
python main.py dosyam.xlsx       # kendi dosyanızla çalışır
python -m unittest               # 11 test
python ekran.py                  # sonucu tarayıcıda görsel ekranla açar
```

Windows'ta `python` komutu tanınmıyorsa aynı komutları `py` ile yazın (`py ekran.py`).

### Etkileşimli sunum

- `py sunum.py` ile sunumu oluşturup tarayıcıda açın. **Akışı oynat** ile Excel'den siparişe geçişi izleyin. Tabloda bir ürüne tıklayarak iki yöntemin hatalarını, tahmini ve koli hesabını inceleyin.
- `py sunum.py --html` yalnızca **sunum.html** dosyasını üretir. Siteye bu tek dosyayı koymak yeterli. Grafikler, çizimler ve indirilebilir Excel raporu dosyanın içindedir. Görüntülemek için Python veya internet gerekmez.
- **Codex'in eklediği bölüm** `sunum.py` ve `sunum_kaynak/` içindeki arayüzdür. Python her seferinde geçici klasörde `ornek_veri_uret.uret` ile aynı uydurma Excel'i üretir. `ekran.ekran_verisi` mevcut tahmin ve sipariş hesaplarını çalıştırır. JavaScript sonuçları görselleştirir. Örneğin kesme taşı için yaklaşık 21,3 adet tahmin ve 15 adet alt sınır, stok sıfırken 25'lik iki koli siparişe dönüşür. Taslak hiçbir yere gönderilmez.

### Görsel ekran

`ekran.py` aynı hesabı yapar, Excel raporunu üretir ve sonucu tarayıcıda açar. Üstte programın akışı adım adım çalışır: Excel okunur, iki tahmin yöntemi denenir, geri test kazananı seçer, sipariş hesaplanır. Altında ürün tablosu, seçilen ürünün satış grafiği ve hesabın adım adım dökümü, en altta tedarikçi başına sipariş taslağı yer alır.

![Görsel ekran](ekran.png)

Örnek çıktı:

```
Ürün                        Stok  Tahmin  Yöntem              Durum      Sipariş
--------------------------------------------------------------------------------
115 mm kesme taşı              0    21.3  doğrusal regresyon  TÜKENDİ         50
Rulo bant 50 mm               14    10.0  hareketli ortalama  AZALIYOR        24
8 mm dübel (100'lü)           50    35.0  hareketli ortalama  AZALIYOR        20
...
SİPARİŞ TASLAĞI (tedarikçi başına)
  Marmara Tedarik
    - 115 mm kesme taşı: 50 adet
    - Silikon (beyaz): 12 adet
```

### Kendi Excel dosyanız

| Sayfa | Sütunlar |
|---|---|
| `Stok` | `urun_kodu`, `urun_adi`, `stok`, `alt_sinir`, `tedarikci`, `koli_adedi` |
| `Satislar` | `hafta`, `urun_kodu`, `adet` (her satır bir ürünün bir haftalık satışı) |

## Dosyalar

| Dosya | Görevi |
|---|---|
| `main.py` | Giriş noktası: dosyayı okur, hesaplar, ekrana ve Excel'e yazar |
| `stok_tahmin/tahmin.py` | Hareketli ortalama, doğrusal regresyon, geri test ve yöntem seçimi |
| `stok_tahmin/siparis.py` | Sipariş miktarı, koli yuvarlaması, durum, tedarikçiye göre gruplama |
| `stok_tahmin/veri.py` | Excel okuma ve yazma (openpyxl) |
| `ekran.py` + `ekran_sablon.html` | Görsel ekran: hesabı yapar, sonucu bir HTML sayfasına yazıp tarayıcıda açar |
| `ornek_veri_uret.py` | Sabit tohumla (seed 42) tekrar edilebilir örnek veri üretir |
| `tests/test_hesap.py` | Hesapların ve uçtan uca akışın testleri |

Regresyon hazır bir kütüphaneyle değil, formülüyle yazıldı. Böylece hesabın nasıl yapıldığı kodda görülüyor:
`b = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²`, `a = ȳ − b·x̄`.

## Yapay zekâ kullanımı

İlk sürüm **Claude Code** (Anthropic) ile geliştirildi. Etkileşimli sunum daha sonra **Codex** (OpenAI, GPT-6.3 Astra modeli) ile eklendi.

- **Fikir:** Yapay zekâyla birlikte, gerçek bir ihtiyaçtan (Excel'de stok tutan firmalar) yola çıkarak konu seçildi. Kapsam bilerek küçük tutuldu: tek dosya girdi, iki tahmin yöntemi, tek rapor.
- **Tasarım:** Programın dört parçaya bölünmesi (okuma, tahmin, sipariş, rapor) ve her parçanın tek bir işi yapması yapay zekâyla tartışılarak belirlendi.
- **Kodlama:** Kod Claude Code'a yazdırıldı. Her fonksiyonun ne yaptığı yapay zekâya açıklatıldı. Hesaplar elle hesaplanabilecek örneklerle kontrol edildi. Örneğin stok 12, tahmin 9, alt sınır 10 ve koli 5 için sipariş 10 adet çıkmalı.
- **Test ve hata ayıklama:** Testler de yapay zekâyla yazıldı. Kenar durumların her biri bir teste bağlandı: veri yok, tek hafta veri, satış hep düşünce tahminin eksiye inmemesi. İlk çalıştırmada Windows terminalinde Türkçe harfler bozuk çıktı; çıktı UTF-8'e ayarlanarak düzeltildi.
- **Görsel ekran:** Terminal çıktısı sonucu gösteriyordu ama hesabın nasıl yapıldığını göstermiyordu. Claude Code'a "n8n gibi akışı gösteren, her ürünün hesabını adım adım açan bir ekran" diye tarif ettim. Python hesabı aynen kaldı; ekran yalnız sonucu tarayıcıda gösteriyor.
- **Ders:** Yapay zekâ kodu hızlı yazıyor. Ama doğru olup olmadığını anlamak için formülü ve örnek hesabı kendim takip etmem gerekti. Regresyonu hazır kütüphane yerine formülüyle yazmayı bu yüzden seçtim.

## Sınırlar

- Örnek veri uydurmadır, gerçek bir firmaya ait değildir.
- Tahmin yalnız geçmiş satışa bakar. Bayram, kampanya ya da mevsim etkisini bilmez.
- En az 3 haftalık satış yoksa yöntem karşılaştırılamaz; program hareketli ortalamaya düşer.
