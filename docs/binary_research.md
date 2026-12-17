# İkili Opsiyon Strateji Araştırması — İlk Sonuçlar

Tarih: 2026-11-18. Kaynak: Yahoo Finance 1 dakikalık veri, OTC olmayan 10 döviz çifti.

## 1. Gecikmesiz giriş (sinyal mumunun kapanışından)

```
Eğitim: 2026-10-20 06:18 → 2026-11-10 00:00
Test:   2026-11-10 00:00 → 2026-11-18 06:19
Ödeme %85 → başa baş kazanma oranı %54.05
Giriş gecikmesi: 0 mum
Denenen kombinasyon: 1056

strateji            parametre                    vade      seans |          eğitim |            test       p  geçti
zscore_reversion    n=10,z=2.5                     2d        all | %63.92 n=898    | % 66.1 n=410        0.0  EVET
zscore_reversion    n=10,z=2.5                     5d        all | %63.51 n=888    | %63.93 n=402        0.0  EVET
zscore_reversion    n=10,z=2.5                     3d        all | %63.18 n=888    | % 64.6 n=404        0.0  EVET
zscore_reversion    n=10,z=2.5                     1d        all | %62.57 n=895    | %67.85 n=395        0.0  EVET
zscore_reversion    n=20,z=3.0                     5d        all | % 60.7 n=743    | %59.81 n=316     0.0229  hayır
roc_reversion       n=1,z=3.0                      1d        all | %59.91 n=1938   | %59.53 n=850     0.0008  EVET
rsi_reversion       n=5,lo=10,hi=90                2d ny_overlap | %59.65 n=518    | %59.89 n=177     0.0692  hayır
roc_reversion       n=1,z=3.0                      1d       asya | %59.01 n=444    | %58.48 n=224     0.1033  hayır
roc_reversion       n=1,z=2.0                      1d        all | %58.92 n=9329   | %61.46 n=3931       0.0  EVET
rsi_reversion       n=5,lo=10,hi=90                1d ny_overlap | %58.89 n=754    | %56.88 n=269     0.1927  hayır
zscore_reversion    n=20,z=3.0                     1d        all | %58.65 n=873    | %60.05 n=378      0.011  hayır
zscore_reversion    n=20,z=3.0                     3d        all | %58.57 n=770    | %61.52 n=330     0.0039  hayır
zscore_reversion    n=50,z=3.0                     5d        all | %58.53 n=1143   | %65.87 n=501        0.0  EVET
zscore_reversion    n=20,z=3.0                     2d        all | %58.43 n=789    | %63.42 n=339     0.0003  EVET
roc_reversion       n=1,z=1.5                      2d       asya | %58.05 n=5356   | %59.01 n=2408       0.0  EVET

Testi geçen strateji: 9 / 15 (eşik p < 0.0033)
```

## 2. Gerçekçi giriş (1 dakika gecikmeli)

```
Eğitim: 2026-10-20 06:18 → 2026-11-10 00:00
Test:   2026-11-10 00:00 → 2026-11-18 06:19
Ödeme %85 → başa baş kazanma oranı %54.05
Giriş gecikmesi: 1 mum
Denenen kombinasyon: 1056

strateji            parametre                    vade      seans |          eğitim |            test       p  geçti
streak_momentum     m=6                            5d       asya | %55.15 n=437    | %53.72 n=188     0.5652  hayır
roc_momentum        n=1,z=3.0                      1d       asya | % 55.1 n=412    | %43.56 n=202     0.9989  hayır
rsi_reversion       n=5,lo=10,hi=90                3d     londra | %55.06 n=474    | %51.48 n=169      0.773  hayır
zscore_reversion    n=20,z=2.5                     3d     londra | %54.93 n=670    | %54.44 n=259     0.4751  hayır
zscore_reversion    n=20,z=3.0                     1d        all | %54.91 n=754    | %52.02 n=321     0.7839  hayır
rsi_reversion       n=5,lo=10,hi=90                2d     londra | %54.85 n=505    | %48.07 n=181     0.9546  hayır
rsi_reversion       n=5,lo=10,hi=90                1d ny_overlap | %54.24 n=507    | %57.71 n=175     0.1852  hayır
roc_reversion       n=15,z=2.0                     3d ny_overlap | %54.23 n=662    | %51.62 n=308     0.8194  hayır
rsi_reversion       n=5,lo=10,hi=90                1d     londra | %53.95 n=582    | %52.34 n=214     0.7166  hayır
roc_reversion       n=15,z=2.0                     5d ny_overlap | %53.85 n=546    | %47.83 n=253     0.9799  hayır
zscore_reversion    n=50,z=2.5                     1d     londra | %53.72 n=1009   | %52.14 n=397     0.7925  hayır
rsi_reversion       n=5,lo=10,hi=90                2d ny_overlap | %53.54 n=452    | %50.65 n=154     0.8235  hayır
streak_momentum     m=6                            3d ny_overlap | %53.44 n=378    | %47.01 n=134     0.9574  hayır
streak_momentum     m=7                            5d        all | %53.42 n=657    | %48.59 n=249     0.9635  hayır
zscore_reversion    n=20,z=3.0                     5d        all | %53.34 n=748    | %50.47 n=319       0.91  hayır

Testi geçen strateji: 0 / 15 (eşik p < 0.0033)
```

## 3. Neden bu kadar farklı?

Gecikmesiz girişte bazı stratejiler %60–68 kazanıyor gibi görünüyor, ama:

- Dakikalık getirilerde güçlü **negatif otokorelasyon** var (USDCAD -0,31, GBPJPY -0,16, EURUSD -0,13). Gerçek döviz piyasası bu kadar düzenli tersine dönmez; bu, veri akışındaki fiyat sıçramalarının (kotasyon gürültüsü) izidir.
- Giriş yalnızca **1 dakika** geciktirildiğinde aynı stratejilerin kazanma oranı her çiftte **%49–52**'ye düşüyor.
- Gecikmeli testte 1056 kombinasyonun **hiçbiri** test döneminde başa baş oranını (%54,05) anlamlı şekilde geçmedi.

**Sonuç:** Bu veride ikili opsiyonda kullanılabilir bir avantaj bulunmadı. Görünen kazanç, ancak sinyalden saniyeler içinde ve gürültünün aynısını taşıyan bir fiyat akışında işlem açılırsa var olabilir. Pocket Option'ın akışında böyle bir durum olup olmadığı bilinmiyor; bunu yalnızca demo hesapla `python -m binary.live` ölçebilir.

## 4. Sınırlar

- Yalnızca ~1 aylık veri (Yahoo 1 dakikalık veriyi 30 günle sınırlıyor). `python -m binary.data` her gün çalıştırılırsa veri birikir; araştırma birkaç ay sonra tekrarlanmalı.
- EURUSD, GBPUSD ve AUDUSD için Yahoo yalnızca kapanış fiyatı veriyor.
- Pocket Option'ın fiyat akışı Yahoo'dan farklıdır.

---

# 2. ve 3. tur: elenenlerin yerine denenmemiş aileler

**Hedef:** günde 200 $. %85 ödemede işlem başı beklenen kâr = stake × (kazanma × 1,85 − 1). Örneğin günde 50 işlemle 200 $ için en az **%58** kazanma ve ~55 $ stake gerekir. %54'ün altında her işlem ortalamada para kaybettirir.

## 1. tur — elendi
zscore, RSI, ardışık mum, ROC momentum/geri dönüş, EMA geri çekilme: gerçekçi girişte 1056 kombinasyonun hiçbiri geçmedi (%49–52). Canlı sanal motordan çıkarıldı.

## 2. tur — denenmemiş 7 aile (236 kombinasyon)

```
lead_lag      k=2,z=2.5                                1d | % 52.9 n=1554   | %52.97 n=623     0.7202  hayır
lead_lag      k=2,z=2.0                                2d | %52.18 n=3494   | %51.78 n=1406     0.959  hayır
triangle      n=240,z=2.5                              3d | %53.94 n=1370   | %53.12 n=544     0.6836  hayır
triangle      n=240,z=2.5                              1d | %53.03 n=1567   | %52.93 n=631     0.7276  hayır
usd_basket    k=5,z=2.0                                3d | %53.92 n=855    | %51.55 n=322     0.8306  hayır
usd_basket    k=15,z=2.0                               2d | %52.95 n=542    | %53.53 n=170     0.5848  hayır
breakout      n=120,mode=rev                           3d | %51.32 n=6699   | %51.82 n=2667    0.9903  hayır
breakout      n=120,mode=rev                           2d | %51.19 n=7626   | %51.23 n=3020    0.9991  hayır
mtf_pullback  slow=12,rsi_n=3                          2d | %51.47 n=12692  | %51.57 n=5521    0.9999  hayır
mtf_pullback  slow=6,rsi_n=3                           3d | %51.41 n=10814  | %51.92 n=4663    0.9984  hayır
vol_filtered  regime=high,z=2.5                        3d | %51.89 n=607    | % 54.2 n=286     0.5045  hayır
vol_filtered  regime=high,z=2.5                        5d | %51.85 n=594    | %54.74 n=285     0.4318  hayır
seasonality   min_obs=15,bias=0.2                      2d | %75.74 n=6524   | %50.81 n=2535    0.9995  hayır
seasonality   min_obs=10,bias=0.2                      1d | %75.73 n=20563  | %49.56 n=8766       1.0  hayır

Aile bazında test döneminin en iyisi (en az 100 işlem):
  lead_lag         64 kombinasyon, en iyi test %56.17 (n=235)
  triangle         36 kombinasyon, en iyi test %55.15 (n=544)
  usd_basket       48 kombinasyon, en iyi test %57.58 (n=422)
  breakout         32 kombinasyon, en iyi test %52.5 (n=3556)
  mtf_pullback     24 kombinasyon, en iyi test %54.26 (n=1410)
  vol_filtered     16 kombinasyon, en iyi test %54.74 (n=285)
  seasonality      16 kombinasyon, en iyi test %51.17 (n=7846)

Testi geçen: 0 / 14 (eşik p < 0.0036)
```

- **Mevsimsellik (saat × dakika):** eğitimde %75, testte %50. Veri madenciliğinin klasik tuzağı; elendi.
- **Kırılım, çoklu zaman dilimi:** %51–52; elendi.
- **Çiftler arası aileler (lead_lag, triangle, usd_basket) ve yüksek oynaklık filtresi:** %52–55. Tek çift stratejilerinden belirgin şekilde iyi ama anlamlı değil. Canlı sanal motora bunlar alındı; seçici canlıda ölçecek. ("En iyi test" sütunu, test dönemine bakılarak seçildiği için kanıt değildir.)

## 3. tur — çiftler arası özellikli ML (Qlib alfa faktörü fikri)

```

 expiry  threshold  trades  win_rate   edge  ev_per_trade  p_value
      1       0.53     630     53.65  -0.40         -0.75   0.5960
      1       0.55      69     46.38  -7.68        -14.20   0.9193
      1       0.57       5     40.00 -14.05        -26.00   0.8598
      1       0.60       0       NaN    NaN           NaN      NaN
      2       0.53    2134     52.67  -1.38         -2.56   0.9038
      2       0.55     395     54.18   0.12          0.23   0.5005
      2       0.57      87     56.32   2.27          4.20   0.3757
      2       0.60       3    100.00  45.95         85.00   0.1544
      3       0.53    3099     50.44  -3.62         -6.69   1.0000
      3       0.55     719     54.38   0.33          0.61   0.4449
      3       0.57     222     50.00  -4.05         -7.50   0.8996
      3       0.60      43     46.51  -7.54        -13.95   0.8740
      5       0.53    4779     50.66  -3.39         -6.28   1.0000
      5       0.55    1488     51.28  -2.78         -5.14   0.9852
      5       0.57     482     56.85   2.79          5.17   0.1181
      5       0.60     115     51.30  -2.75         -5.09   0.7534
```

Şimdiye kadarki en yakın sonuç: birçok satır başa başın hemen altında ya da üstünde (%53–57). Ama 16 test arasında en iyisi bile p = 0,12; anlamlı değil. Günde 200 $ için gereken %58'e ulaşan, kanıtlanmış bir şey yok.

## GitHub'daki ajan/projeler — karar

| Proje | Karar | Gerekçe |
|---|---|---|
| FreqAI (Freqtrade) | **Fikri alındı** | Günlük yeniden eğitim → `binary/ml.py` |
| Microsoft Qlib | **Fikri alındı** | Alfa faktörleri + kayan pencere testi → `binary/round3.py` |
| TradingAgents | **Fikri alındı** (sınırlı) | LLM yalnızca günlük değerlendirme yapar → `binary/review.py`; dakikalık kararda gürültüye boğulur ve pahalıdır |
| FinRL | **Alınmadı** | Pekiştirmeli öğrenme bu veri miktarında ezberler; avantaj kaynağı eklemez |
| Freqtrade, Jesse, Hummingbot (botun kendisi) | **Alınmadı** | Kripto borsaları için; ikili opsiyonla çalışmaz |
| "Pocket Option bot / sinyal" depoları | **Kesinlikle alınmadı** | Resmî olmayan API kullanır (hesap kapatma riski), bir kısmı giriş bilgisi toplar; hiçbiri doğrulanabilir sonuç sunmaz |

**Asıl darboğaz ajan değil, veri.** Yahoo verisi Pocket Option'ın fiyat akışı değil; saniye düzeyinde de değil. En değerli sonraki adım: kullanıcının PC'sindeki Pocket Option kayıtlarıyla (platformun kendi akışı) aynı testleri tekrarlamak.

---

# 4. Pocket Option'ın kendi verisiyle test (16 Kasım canlı demo kaydı)

Kaynak: kullanıcının PC'sindeki "Yön tahmini botu" oturumunun canlı kaydı (`results_20261116.jsonl`, 222.763 sinyal, 41 strateji, 19 parite, 09:36–16:37 UTC). Veri depoya eklenmedi; analiz kodu `binary/pocket_log.py`.

## Ödemeler beklenenden çok düşük
- Medyan ödeme **%75**; sinyallerin **%41,7**'sinde ödeme %70'in altında, %10'unda %40 ve altında.
- Pariteye göre büyük fark: GBPUSD medyan %50 (başa baş %66,7), GBPJPY %86.
- Gün içinde düşüyor: 09 UTC medyan %89 → 12 UTC %69.
- Gerçek ödemelerle ağırlıklı başa baş **%60,3**; kayıttaki genel isabet **%48,84** → işlem başı beklenen **−%18**.
- Yalnızca yüksek ödemeli işlemler: ödeme ≥ %85'te isabet %48,74 (başa baş %53,16); ≥ %90'da %48,20 (başa baş %52,19).

## Gizli avantajlı köşe var mı?
Strateji (40), parite (19), vade (4), saat (7), strateji×vade (148), strateji×parite (472) hücrelerinin **hiçbiri** Bonferroni eşiğini geçmedi. En iyi görünen strateji×parite hücreleri (%62–67, 100–377 işlem) 472 hücre arasında şans eseri beklenecek düzeyde.

## Yahoo'daki "sahte ortalamaya dönüş" Pocket'ta var mı?
Pocket akışında dakikalık getirilerin otokorelasyonu Yahoo'dakinden belirgin şekilde zayıf (EURUSD 0,000 vs Yahoo −0,13; USDCAD −0,12 vs −0,31). Yahoo'da gecikmesiz girişte görülen %60+ kazanç büyük ölçüde Yahoo verisine özgüydü; Pocket'ta yakalanacak bir şey değil.

## Bu oturumun adayları, Pocket verisinde (örneklem dışı)
Yahoo'da seçilmiş 6 aday × 4 vade × 2 gecikme = 48 test; gerçek ödemelerle **hiçbiri** Bonferroni eşiğini (p < 0,00104) geçmedi. Çiftler arası adaylar 7 saatlik seride çok az sinyal üretti (1–18 işlem); değerlendirilemez.

## Sonuç
İki bağımsız çalışma (Yahoo + HistData + Pocket'ın kendi akışı + 222 bin canlı demo sinyal) aynı sonuca varıyor: 1–5 dk vadede Pocket Option'da kârlı bir yön tahmini yok. Düşük ve değişken ödemeler, isabet %50'nin biraz üstüne çıksa bile işlemi zarara sokuyor.

---

# 5. Daha uzun vade: 15 ve 30 dakika

Tüm turlar 15/30 dk vadeyle yeniden çalıştırıldı (Yahoo, 30 gün, 10 parite, 1 dk giriş gecikmesi). 15+ dk için daha uzun geriye bakan parametreler eklendi (z-skor 60–240, ROC 15–60, kırılım 240–480, üçgen 480–960 vb.).

| Tur | Kombinasyon | Testi geçen | Test döneminde en iyi (yeterli işlemle) |
|---|---|---|---|
| 1 — kural stratejileri | 856 | 0 / 15 | eğitimin en iyileri testte %44–55 |
| 2 — çiftler arası, kırılım, mevsimsellik… | 166 | 0 / 14 | %48–53 (mevsimsellik yine eğitimde %75 → testte %51) |
| ML (tek parite) | 8 | 0 | 30 dk, eşik 0,60: %56,4 (n=172, p=0,29) |
| 3 — çiftler arası ML | 8 | 0 | 30 dk, eşik 0,60: %56,1 (n=540, p=0,18) |

**Gözlem:** Çiftler arası ML'de 30 dk vadede eşik yükseldikçe isabet düzenli artıyor (%52,1 → %54,8 → %56,1). Zayıf bir sinyalin işareti olabilir; ancak anlamlı değil, test dönemi yalnızca ~8 gün ve Pocket'ın gerçekçi ödemesinde (%75 → başa baş %57,1) yine zararda. Daha fazla veri biriktikçe (günlük görev) yeniden bakılmalı.

**Sonuç:** Vadeyi 15–30 dk'ya uzatmak tabloyu değiştirmedi; kalıcı ve kanıtlanmış avantaj yok.

---

# 6. Daha fazla veri ve ön kayıt

**Neden ön kayıt?** "Testi geçene kadar dene" yaklaşımında yeterince deneme yapılınca bir şey mutlaka şans eseri geçer. Bu yüzden keşifte iyi görünen her aday parametreleri dondurularak `binary/candidates.json`'a tarihle yazılır ve yalnızca **kayıt tarihinden sonra oluşan** veride test edilir (`binary/registry.py`, günlük görevde `forward_validation.txt`).

**5 dk veriyle (≈84 gün) çiftler arası ML, 30 dk vade, eşik 0,60:**
- Keşif: 2.856 işlem, **%56,86** (%85 ödemede başa baş %54,05); 10 paritenin 9'u, 9 haftanın 7'si başa başın üstünde. Giriş 5 dk gecikmeli (temkinli).
- **Zayıflıyor:** ilk yarı %59,2 → ikinci yarı %54,7; son haftalar %51,7 / %55,4 / %50,9 / %56,2.
- **1 Kasım'da kaydedilmiş olsaydı:** sonraki 17 günde 691 işlem, %54,56, p = 0,41 → **KALDI**.
- %75 ödemede (Pocket medyanı) başa baş %57,14; keşif sonucu bile bu eşiğin altında.

Aday `cross_ml_30m_p60` olarak 18 Kasım'da kaydedildi. Günde ~45 işlem ürettiği için 300 işleme ~7 iş gününde ulaşır; o zamana kadar durum **BEKLİYOR**.

---

# 7. TradingView "UT Bot Alerts" testi

Kullanıcının kullandığı ayarlar: Key Value 1, ATR Period 10, Heikin Ashi kapalı, 1 dk grafik (AUDCHF). Gösterge `binary/utbot.py`'de Pine Script mantığıyla birebir yazıldı ve kullanıcının 18 Kasım 12:00–12:36 (UTC+2) AUDCHF ekran görüntüsündeki sinyaller (Buy ~12:13, Sell ~12:18, Buy ~12:23) 1–2 dk farkla yeniden üretildi (fark veri kaynağından).

| Veri | Vade | Gecikmesiz giriş | 1 mum gecikmeli | Başa baş |
|---|---|---|---|---|
| Yahoo, 30 gün, 11 parite (%85 ödeme) | 1 dk | **%44,4** (68.699 işlem) | %49,8 | %54,05 |
| | 5 dk | %45,4 | %49,7 | |
| | 15 dk | %47,1 | %50,0 | |
| | 30 dk | %48,2 | %49,7 | |
| Pocket'ın kendi fiyatları, gerçek ödemeler | 1 dk | %47,9 (1.719) | %48,3 | ~%58,6 |
| | 5 dk | %49,2 | %51,6 | |
| | 15 dk | %54,0 (378) | %55,4 (352) | |

Diğer popüler ayarlar (Key 2/ATR 1, Key 3/ATR 10, Key 2/ATR 300) ve gerçek high/low ile ATR: hepsi %42–48. **12 testin hiçbiri başa başa yaklaşmadı; kısa vadede yazı-turadan da kötü.**

Neden? UT Bot bir trend takip göstergesi: sinyal, fiyat zaten bir yöne hareket ettikten sonra gelir. 1–5 dk ölçeğinde fiyat kısa hareketlerden sonra hafifçe geri dönme eğiliminde olduğu için giriş çoğu zaman yerel uçta yapılır.

"Tersini yapmak" da çözüm değil: Yahoo'da gecikmesiz tersi %55,6 görünür ama bu, 1. turda görülen veri gürültüsüdür (1 mum gecikmeyle ~%50). Pocket'ta tersi %52,1 olur; gerçek ödemelerle başa baş %58,6.

**"10'da 8" iddiası:** 68.699 işlemde %44,4. 10 işlemlik bir pencerede 8 doğru, bu sistemde de şans eseri sık sık görülür; uzun vadede sonuç zarar.

---

# 8. Kullanıcının TradingView favorileri

Göstergeler açık kaynak mantıklarıyla, varsayılan ayarlarla `binary/tv_indicators.py`'de yeniden yazıldı (kaynak kodlarıyla satır satır karşılaştırılamadı; TradingView'e bu ortamdan erişim yok). JCFBaux Volatility yön üretmediği için diğerlerine yüksek/düşük oynaklık filtresi olarak eklendi.

**Yahoo, 30 gün, 11 parite, %85 ödeme (başa baş %54,05) — isabet aralığı:**

| Gösterge | Gecikmesiz (1/5/15/30 dk) | 1 mum gecikmeli |
|---|---|---|
| UT Bot (QuantNomad) | %44,4 – %48,3 | %49,7 – %50,1 |
| Trendlines with Breaks (LuxAlgo) | %43,5 – %47,3 | %49,2 – %50,9 |
| TRAMA (LuxAlgo) | %43,2 – %50,2 | %49,7 – %51,0 |
| Gaussian N-Pole (Loxx) | %48,4 – %50,5 | %50,1 – %51,0 |
| RSI Divergence (Libertus) | %49,0 – %50,5 | %48,7 – %50,8 |
| RSI Gizli Divergence | %47,6 – %50,5 | %48,0 – %52,4 |
| S/R Channels (LonesomeTheBlue) | %42,4 – %48,1 | %49,0 – %50,9 |

Oynaklık filtresiyle en iyisi: RSI Divergence + yüksek oynaklık, 30 dk: %54,98 (1.597 işlem, p = 0,24).

**Pocket'ın kendi fiyatları, gerçek ödemeler (başa baş ~%58,6):** hepsi %27–59, yüksek isabetliler çok az işlemli (örn. RSI Divergence 30 dk %58,6, 58 işlem).

**Sonuç:** İki veri setinde 336 testin hiçbiri Bonferroni eşiğini geçmedi. Trend takip eden göstergeler (UT Bot, Trendlines, TRAMA, S/R kırılımı) 1–5 dk'da yazı-turadan belirgin şekilde kötü (%42–46): sinyal hareket bittikten sonra geliyor.

---

# 9. Kullanıcının dokunuş sayısı okuması

Kullanıcının grafik çizimlerinden çıkarılan iki kural `binary/touches.py`'de sonuca bakmadan sabitlendi: **R3** — destek/dirence 3. dokunuşta dönüş; **R5** — 5+ dokunuşta kırılım. Seviyeler son 60 mumun pivotlarından, dokunuş toleransı ortalama 1 dk hareketin yarısı.

| Kural | Yahoo (30 gün, 11 parite) | Pocket (gerçek ödemeler) |
|---|---|---|
| R3 3. dokunuşta dönüş | %49,6 – %51,4 (5–15 bin işlem) | %48,7 – %56,4 (118–382 işlem; başa baş ~%58,5) |
| R5 5+ dokunuşta kırılım | %45,6 – %51,5 (800–2.700 işlem) | 16–40 işlem, değerlendirilemez |

12 + 12 testin hiçbiri Bonferroni eşiğini geçmedi. R5 1–5 dk'da yazı-turadan kötü (%45–48): çok test edilen seviye kısa vadede çoğu zaman tutuyor; ama tersi de (%52–54) gerçekçi ödemelerle başa başın altında.

---

# 10. Kullanıcının gözle okuma testi (ilk 30 grafik)

"Yön Okuma Testi" sayfasında rastgele seçilmiş 250 gerçek 1 dk grafik (7 parite, 30 gün); kullanıcı çizim yapıp 5 dk vadeli CALL/PUT/işlem yok kararı veriyor.

| | Sonuç |
|---|---|
| Cevaplanan | 30 (27 işlem, 3 işlem yok) |
| İsabet | **16/27 = %59,3** — %95 güven aralığı %41–%75, p = 0,36 (başa baş %54'e göre) |
| Önceki oyunlarla toplam | 40 işlemde 24 doğru (%60), p ≈ 0,27 |
| Yön dağılımı | 21 CALL / 6 PUT (gerçekte 15/15) — belirgin CALL eğilimi |
| İşlem yok | Ortalama hareket 1,4 pip (işlem alınanlarda 2,9 pip) — sakin piyasayı seçerek atlıyor |
| Mühürlü kural (karşılaştırma) | Aynı 27 grafikte 18/27; ama 12.735 rastgele anda %50,2 — küçük örneklemde şans |

**Sonuç:** Henüz belirsiz. %59 başa başın üstünde, ama 27 işlemde yazı-turadan ayırt edilemiyor. Karar için ~200 işlem gerekiyor.

---

# 11. "Teyitli kırılım" — otomatik versiyon

Kullanıcının testte 4/4 tutan "fiyat çizgiyi geçmiş ve ötesinde duruyor" okuması, sonuçlara bakılmadan `binary/breakout_confirm.py`'de sabitlendi: son 60 mumdan yatay (en az 2 dokunuşlu) veya trend (son iki pivot) çizgi; kapanış çizgiyi geçer ve sonraki 1–2 mum da ötesinde kapanırsa kırılım yönünde işlem.

| Veri | 24 varyantın isabeti | Başa baş |
|---|---|---|
| Yahoo, 30 gün, 11 parite (5–21 bin işlem/varyant) | %47,4 – %50,7 | %54,05 |
| Pocket'ın kendi fiyatları, gerçek ödemeler (118–559 işlem) | %37 – %54,5 | ~%58,5 |

Hiçbiri Bonferroni eşiğini geçmedi. En iyi varyantla (trend, 2 mum teyit, 5 dk, gerçekçi giriş) 1.000 $ / 10 $ işlem simülasyonu: %50,7 isabetle hesap %85 ödemede 962 işlemde (~1,2 gün), %75 ödemede 614 işlemde (~0,8 gün) sıfırlandı.

Not: Otomatik çizgiler kullanıcının çizdiği çizgilerle birebir aynı değil; kullanıcının gözle seçtiği "teyitli kırılım"lar (4/4) bu kuralın yakalayamadığı bir şey içeriyor olabilir. Bu ancak kullanıcının kendi işaretlediği daha fazla örnekle sınanabilir.

## 12. Kullanıcının kazandığı işlemlerden çıkarılan trend kuralı (28 Kasım 2026)

Yön Okuma Testi'nde 30 grafik: 27 işlem, 16 doğru (%59,3; %85 ödemede başa baş %54,05,
şansla bu kadar ya da daha iyi sonuç olasılığı p = 0,37 — örnek henüz çok küçük).
Kazançların 12/16'sında karar son 20 dakikanın yönüyle aynıydı, kayıplarda 5/11:
trend yönünde açılan işlemler 12/17, trende karşı açılanlar 4/10.

Bu gözlemden üç kural sonuçlara bakılmadan sabitlendi (`binary/user_trend.py`):
T1 trend yönünde (20 dk getirisi ≥ 3 × ortalama 1 dk hareket ve EMA10/EMA30 aynı yönde),
T2 = T1 + son 5 dk geri çekilme, T3 = T1 + fiyat 30 dk aralığının trend tarafında.

Sonuç (10 parite, 377.889 dakika, %85 ödeme, 12 test):

| Kural | Gecikme 1, vade 5 dk | Gecikme 1, vade 15 dk |
|---|---|---|
| T1 trend yönünde | 39.170 işlem, %49,98 | 17.915 işlem, %49,85 |
| T2 + geri çekilme | 16.908 işlem, %49,08 | 11.178 işlem, %49,31 |
| T3 + aralığın trend tarafı | 37.992 işlem, %49,98 | 17.666 işlem, %49,96 |

Hiçbiri başa başa yaklaşmadı (hepsi p = 1,0; gecikme 0'da da %47,9–50,5). Aynı kural testteki
250 grafikte 147 işlemde %44,9; kullanıcının cevapladığı grafiklerde 17 işlemde 8 doğru.
Yani kullanıcının kazancını açıklayan şey "trend yönünde girmek" değil: mekanik trend kuralı
kullanıcının seçtiği grafiklerde bile %47'de kalıyor. Kullanıcının gözle yaptığı seçimde
başka bir şey olabilir; bunu ayırt etmek için ~200 cevap gerekir (o zaman %59 sürerse p ≈ 0,07).

## 13. Yalnızca "emin olunan" işlemler (hedef: 100 işlemde 80 doğru)

Fikir: model çok emin değilse işleme girme. `binary/confident.py`: 1–60 dk getiriler, aralık
konumu, EMA farkı, oynaklık, mum gövdesi, saat ve paritelerle gradyan artırmalı model; yalnızca
olasılık ≥ %74 ya da ≤ %26 iken, 1 dk gecikmeli giriş, 5 dk vade, aynı paritede örtüşme yok.

- Tek bölmede (Ekim → 10–27 Kasım) en emin 100 tahmin %61–63 tuttu. Aynı yöntem farklı bölme
  tarihleriyle: %53, %58, %46; ters yönde %60. Yani tek bölmedeki sonuç şanstı.
- Gerçekçi sınama (her gün yalnızca önceki 30 günle yeniden eğitim, 23 gün): **376 işlem,
  %50,3** (başa baş %54,05, p = 0,94). Güven eşiği yükseltmek isabeti artırmıyor; modelin
  "eminim" dediği yerler de yazı-tura.
- Örnek: "tutana kadar dene" yapılırsa Ekim'de %70+ görünen 20 kural Kasım'da %52'ye düştü.

Sonuç: elimizdeki veriyle 1–15 dk yönde %80'e, hatta kârlı %54'e ulaşan bir seçicilik yok.
Aday ileri doğrulamaya alınmadı (geçmişte zaten kaldı).

## 14. RSI + MACD kayıplarına kullanıcının düzeltmeleri

Temel kural (RSI 30/70 + MACD kesişimi, 1 mum sonra giriş, 5 dk): Ekim–20 Kasım 2.273 işlem %50,5;
ayrılmış hafta (21–27 Kasım) 408 işlem %53,4. Rastgele 8 kayıp grafiği kullanıcıya gösterildi;
kullanıcının yorumları kurala çevrildi, sonuca bakmadan sabitlendi (`binary/rsi_macd.py`):

| Düzeltme | Ekim–20 Kasım | Ayrılmış hafta |
|---|---|---|
| Kesişim mumunda gir (gecikme 0) | 2.282 işlem, %48,9 | 410 işlem, %53,9 |
| F2a doji + RSI trend tarafında → girme | 1.637, %50,8 | 288, %53,5 |
| F2b aynı durumda ters yöne gir | 2.273, %50,9 | 408, %51,7 |
| F3a mum kırılımı şart | 688, %48,8 | 104, %58,7 |
| F3b ters trendde kırılım şart | 753, %49,5 | 120, %55,8 |
| F3c F3b + MACD düzeltmesi ufak değil | 133, %54,1 | 25, %56,0 |

Hiçbiri iki dönemde birden başa başı anlamlı şekilde geçmedi. F3a ayrılmış haftada %58,7 ama
eğitim döneminde %48,8 (tutarsız); F3c başa başta ama işlem sayısı az. F2a, F3a, F3c 28 Kasım
sonrası yeni veride izleniyor: `python -m binary.rsi_macd --since 2026-11-29`.

## 15. Kullanıcının grafik okumasının kurala dökülmesi (kâr/zarar değil, okuma)

Amaç: kullanıcının MACD kesişimlerinde nereye ve hangi yönde girdiğini kurala çevirmek.
Araç: RSI MACD Çizim Masası (fiyat, RSI, MACD panelleri; çizim, karar ve giriş mumu seçimi).

- **1. set (20 grafik, sonuç görünür):** kullanıcı 17 grafikte girdi, 3'ünde girmedi; girişlerin
  9'u MACD yönünde, 8'i MACD'nin tersine. Notlardaki ana ölçüt RSI'nin 50 çizgisi.
  Eski kural (doji/kırılım/onay mumu) 20 kararın yalnızca 4'üyle aynıydı.
- **Kural v2** (RSI 45–55'te bir mum bekle, 50'den sekerse MACD'nin tersine): 1. sette 14/20 uyum
  (aynı veride kurulduğu için iyimser). Kararları önceden mühürlendi; **2. sette (sonuç gizli)
  uyum 7/20** — genellenmedi.
- 2. set notlarından: "RSI 50'yi geçtiyse MACD yönünde", "geçemediyse tersine", emin değilse bir
  mum bekleme; kullanıcı ayrıca destek çizgisine değip alt fitil bırakan mumda CALL giriyor.
  Girişlerin 15/17'si CALL (yön eğilimi). Kullanıcı RSI 50'yi kesin değil "sınır bölgesi" olarak görüyor.
- **Kural v3** (`binary/user_reading.py`): destek/dirençten fitilli dönüş + RSI 45–55 sınır bölgesi.

Kural v3, sinyal mumunun kapanışında giriş, doğru yön oranı (Ekim–27 Kasım, 7 parite, 1.989 sinyal):

| Girişten sonra | 20 rastgele yeni grafik | Tüm veri |
|---|---|---|
| 1 mum | 10/20 | %48,1 |
| 3 mum | 10/20 | %50,0 |
| 5 mum | 11/20 | %49,0 |

Parçalar (3 mum): RSI 50 sınırında geçemedi → ters %52,0 (325); RSI 50'den uzak → %49,9 (1.289);
RSI 50'yi geçti → %50,0 (154); dirençten üst fitil → %49,5 (93); destekten alt fitil → %42,4 (66).
Hiçbiri yazı-turadan anlamlı şekilde ayrılmıyor. Kullanıcı da bu okumanın "taktik değil yazı tura"
olduğunu kabul etti. Kâr/zarar hesabı bu bölümde bilerek yapılmadı.

**Veri notu:** Yahoo, EURUSD, GBPUSD ve AUDUSD için yalnızca dakika kapanışını veriyor
(O=H=L=C; EURUSD'de kapanışların yarısı değişmiyor). Mum şekline bakan testlerde (fitil, doji,
kırılım, grafik okuma) bu üç parite dışarıda bırakıldı; kapanışa dayalı eski testlerde bu
paritelerin verisinin kaba olduğu akılda tutulmalı.

## 16. Çok büyük 1 dakikalık mumlar (sıçramalar)

`binary/spikes.py`: 1 dk kapanış hareketi, paritenin son 24 saatteki tipik hareketinin ≥ 10 katıysa
sıçrama sayılır. Günlük GitHub görevi bunları `data` dalında `spikes.csv` (birikimli) ve
`spikes.txt` (özet) olarak kaydeder.

21 Ekim – 27 Kasım (7 parite, EURUSD/GBPUSD/AUDUSD hariç): 895 sıçrama. GBPJPY, EURGBP, AUDCAD,
EURJPY ve USDCHF neredeyse her gün sıçrama atıyor. Sıçramaların %66'sı TSİ 00:00–02:00 arasında
(gün dönümü, düşük likidite/geniş fark); ikinci yoğunluk TSİ 16:30 (ABD verileri). Gece
sıçramalarının %67'si 5 dk içinde geri dönüyor; haber sıçramalarında yön yazı-tura (%52 geri).
Bu Yahoo verisi; Pocket Option'ın gece saatlerinde işlem açtırıp açtırmadığı ve aynı sıçramaları
gösterip göstermediği henüz bilinmiyor.

### 16a. Sıçramaların sebebi (haber mi?)

- **Gece sıçramaları haber değil, gün dönümü:** Ekim'de en sık TSİ 00:00, 1 Kasım'dan (ABD kış
  saati) sonra TSİ 01:00. İkisi de New York 17:00 = forex gün kapanışı (rollover): likidite çekilir,
  alış-satış farkı açılır, fiyat kısa süre zıplayıp geri döner.
- **Gündüz sıçramaları haber:** TSİ 16:30 = ABD verileri (ET 08:30; 6 Kasım tarım dışı istihdam,
  USDCAD 39 pip — Kanada istihdamı da aynı dakika); TSİ 03:30 = Avustralya verileri (19 Kasım
  istihdam, AUDCAD −44 pip "Aussie falls after soft jobs data"; 25 Kasım TÜFE, +34 pip "Aussie
  jumps on CPI"); 3 Kasım TSİ 06:30 = RBA faiz kararı (AUDCAD −22 pip).
- **Veri hataları:** 20 Kasım TSİ 02:59'daki USDJPY −123 pip / EURJPY −129 pip "sıçrama" haber
  değil; tek dakikalık hatalı fiyat (bir dakika sonra eski yerinde). `binary/spikes.py` bu tür tek
  dakikalık geri dönüşleri `veri_hatasi_olasi` olarak işaretliyor (972 kayıttan 121'i).

### 16b. Büyük mumlarda Pocket ödeme oranları

Kaynak: kullanıcının 16 Kasım Pocket kaydı (TSİ 12:36–19:36, tek gün; gece verisi yok).
Pocket ödemesi gün içinde parite ve saate göre %20–92 arasında değişiyor (medyan %75; saatlik
medyan 12:00'de %84, 15:00'te %69).

| Parite | Saat (TSİ) | O dakika ödeme | Paritenin gün medyanı |
|---|---|---|---|
| USDCAD | 16:30 (ABD verisi) | %78 | %70 |
| CADJPY | 16:30 | %88 | %79,5 |
| CADCHF | 16:30 | %80 | %81 |
| AUDCAD | 16:30 | %84 | %80 |
| USDCHF | 18:16 | %75 | %66 |
| AUDJPY | 17:41 | %78 | %66 |
| GBPCAD | 16:31 | %47 | %72 |
| AUDCHF | 17:31 | %37 | %58 |
| AUDJPY | 16:34 | %20 | %66 |
| EURCHF | 18:18 | %30 | %78 |

Büyük mum anlarında ödeme genelde düşmüyor (16:30 ABD verisinde çoğu paritede gün medyanının
üstünde, %78–88). Düşük ödemeler (%20–47) o saatlerde zaten dalgalı paritelerde; büyük mumun
sebep olduğu söylenemez. Gece 00–02 (gün dönümü) ödemeleri bilinmiyor; 1 Aralık gecesi demo
denemesinde not edilecek.

### 16c. OTC haberden etkileniyor mu? (4 Eylül 2026, ABD istihdam günü)

Kaynak: kullanıcının PC'de Pocket Option'dan kaydettiği OTC fiyatları (EURUSD OTC ve AUDCHF OTC,
4 Eylül 2026 00:03–17:38 UTC, ~132 bin fiyat). O gün ABD tarım dışı istihdam 12:30 UTC'de
(TSİ 15:30) açıklandı. Karşılaştırma: aynı saatlerin gerçek fiyatı (Yahoo saatlik).

- **OTC fiyatı gerçek fiyattan tamamen kopuk:** OTC EURUSD gün boyu gerçek EURUSD'nin %2,3–2,9
  üstünde (OTC ~1,19, gerçek ~1,16); OTC AUDCHF %0,5–3,6 üstünde ve fark saatten saate değişiyor.
- **Hareketler birbirini izlemiyor:** saatlik değişimlerin korelasyonu EURUSD −0,15, AUDCHF −0,19.
- **Haber anında tepki yok:** 12:30 UTC'deki OTC EURUSD mumu 3,3 pip aralıkla günün sıradan
  mumlarından (medyan 3,6 pip; ilk %63'te). OTC'de gün boyunca ≥6× büyük mum hiç yok.
  AUDCHF OTC 12:28–12:36 arası dalgalı ama günün diğer saatlerinde de aynı büyüklükte mumlar var.

Sonuç: Pocket'ın OTC fiyatları gerçek piyasadan ve ekonomik haberlerden bağımsız üretiliyor.
Haber Masası'nın bilgisi OTC paritelerde işe yaramaz. (Tek gün, iki parite; 30 Kasım ve 4 Aralık
ekran görüntüsü testleriyle doğrulanacak.)

## 17. RSI + MACD birleşimleri — tüm pariteler (8 Aralık 2026)

Soru: RSI ve MACD birlikte ne kadar doğru yön sinyali veriyor? 10 paritenin hepsi (20 Ekim – 7 Aralık, 1 dk mum),
giriş sinyalden 1 mum sonra, vade 1/3/5 dk. Sekiz birleşim sonuca bakmadan sabitlendi (`binary/rsi_macd_grid.py`).

Tüm pariteler birlikte (doğru / yanlış, oran):

| Birleşim | 1 dk | 3 dk | 5 dk |
|---|---|---|---|
| K1 MACD kesişimi | 14.921 / 15.489 (%49,1) | 13.731 / 13.820 (%49,8) | 12.586 / 12.474 (%50,2) |
| K2 RSI 50 kesişimi | 19.220 / 19.742 (%49,3) | 14.780 / 15.387 (%49,0) | 12.514 / 12.696 (%49,6) |
| K3 MACD kesişimi + RSI 50 teyidi | 10.038 / 10.383 (%49,2) | 9.353 / 9.547 (%49,5) | 8.701 / 8.677 (%50,1) |
| K4 Aşırı bölge + MACD kesişimi | 1.490 / 1.607 (%48,1) | 1.660 / 1.561 (%51,5) | 1.642 / 1.594 (%50,7) |
| K5 RSI 30/70 dönüşü | 4.483 / 4.453 (%50,2) | 4.077 / 4.208 (%49,2) | 3.866 / 3.820 (%50,3) |
| K6 RSI 30/70 dönüşü + MACD yönü | 4.013 / 3.974 (%50,2) | 3.689 / 3.804 (%49,2) | 3.534 / 3.460 (%50,5) |
| K7 MACD sıfır kesişimi + RSI 50 | 6.732 / 6.749 (%49,9) | 6.454 / 6.422 (%50,1) | 6.159 / 6.004 (%50,6) |
| K8 İkisi birlikte (3 mum içinde) | 8.599 / 8.965 (%49,0) | 7.599 / 7.911 (%49,0) | 7.222 / 7.295 (%49,7) |

- 24 sonucun hepsi %48–%51,5 aralığında: yazı-tura. En iyisi K4 3 dk %51,5; %85 ödemede başa baş %54,05.
- İki dönemde (20 Kasım öncesi/sonrası) hiçbir birleşim tutarlı biçimde %52'yi geçmedi.
- Parite bazında en yüksek: K4 EURUSD 3 dk ve USDJPY 5 dk %55,7 (~340 işlem, p≈0,04). 240 test yapıldığı için
  Bonferroni eşiği p < 0,0002; bu sonuçlar şansla açıklanır (aynı K4, EURJPY'de %44,1 ve USDCAD'de %40,9 çıktı).
- 100'de 80 hedefine en yakın birleşim bile ~28 puan uzakta.

## 18. RSI + MACD sinyallerini başka göstergelerle ayıklama (8 Aralık 2026)

`binary/indicator_filters.py`: 8 RSI+MACD sinyali × 18 filtre (Bollinger, Stokastik, EMA50, EMA50/200, ADX, ATR, CCI,
Williams %R, seans, mum yönü, fitil) + filtresiz = 304 birleşim, vade 3/5 dk, giriş 1 mum gecikmeli, OHLC verisi olan
7 parite. En iyiler 20 Ekim–19 Kasım'da seçildi, 20 Kasım–7 Aralık'ta (görmediği veri) sınandı.

| Seçim döneminin en iyileri | Seçim | Sınav |
|---|---|---|
| MACD kesişimi + Williams %R uç, 3 dk | 263 / 215 (%55,0) | 111 / 101 (%52,4) |
| Aşırı bölge + MACD + fitil teyidi, 3 dk | 354 / 301 (%54,0) | 164 / 159 (%50,8) |
| RSI 50 kesişimi + ATR yüksek, 5 dk | 674 / 599 (%52,9) | 336 / 293 (%53,4, p=0,09) |
| Aşırı bölge + MACD + Londra seansı, 3 dk | 207 / 186 (%52,7) | 109 / 97 (%52,9) |
| Aşırı bölge + MACD + EMA50/200 trend, 5 dk | 169 / 152 (%52,6) | 71 / 69 (%50,7) |

- Seçimde %55'e kadar çıkan birleşimler sınavda %48–%53'e düştü; hiçbiri sınav eşiğini (p < 0,005) geçmedi.
- Filtreler tek başına da işe yaramadı: her filtre tüm sinyallerle birlikte %48–%51,7 (ATR yüksek sınavda %53,5 ama seçimde %49,3 — tutarsız).
- Sonuç: Ek göstergeler yanlış sinyalleri ayıklamıyor; yalnızca işlem sayısını azaltıyor.

## 19. Kırılım → destek/direnç → senaryo → risk yönetimi (8 Aralık 2026)

Kullanıcı fikri: grafik kırınca seviyeyi destek/direnç olarak çiz, olası senaryoları çiz, riski yöneterek gir.
`binary/breakout_sr.py` (kurallar sonuca bakmadan sabitlendi): seviye = son 20 mumun en yükseği/en düşüğü; 10 mum içinde
S1 momentum (hemen kırılım yönü), S2 geri test (seviyeye dokunup kırılım tarafında kapanış → kırılım yönü),
S3 sahte kırılım (seviyenin öbür tarafında kapanış → ters yön). Risk yönetimi: kırılım mumu > 3 ATR ise girme,
21–24 UTC girme, günde parite başına üst üste 2 kayıptan sonra dur, en fazla 10 işlem. 7 parite, 19.661 kırılım,
giriş 1 mum gecikmeli; kâr işlem başı 10 $, %70 ödeme (başa baş %58,8).

| Senaryo (20 Eki–7 Ara) | Risksiz | Risk yönetimiyle |
|---|---|---|
| S1 Momentum 3 dk | 7.850 / 8.337 (%48,5) −28.420 $ | 609 / 624 (%49,4) −1.977 $ |
| S1 Momentum 5 dk | 7.114 / 7.369 (%49,1) −23.892 $ | 706 / 663 (%51,6) −1.688 $ |
| S2 Geri test 3 dk | 5.513 / 5.672 (%49,3) −18.129 $ | 676 / 668 (%50,3) −1.948 $ |
| S2 Geri test 5 dk | 5.090 / 5.254 (%49,2) −16.910 $ | 596 / 641 (%48,2) −2.238 $ |
| S3 Sahte kırılım 3 dk | 2.484 / 2.603 (%48,8) −8.642 $ | 632 / 651 (%49,3) −2.086 $ |
| S3 Sahte kırılım 5 dk | 2.441 / 2.518 (%49,2) −8.093 $ | 700 / 655 (%51,7) −1.650 $ |

- Risk yönetimi isabeti değiştirmedi (%48–%52); işlem sayısını ~%90 azalttığı için zararı küçülttü.
- Seçim dönemindeki en iyi iki satır (risk yön. S1 5 dk %52,7, S3 5 dk %52,5) sınavda %49,5 ve %50,2'ye düştü.
- S1 momentum risksiz %48,5 (p<0,001): 1 dk grafikte kırılımlar hafifçe geri dönme eğiliminde; tersine girmek %51,5 eder,
  yine başa başın çok altında.

## 20. Açık: gün dönümü sıçramasının tersine giriş — ÖN KAYIT (8 Aralık 2026)

Önceki testlerdeki tesadüf olmayan iki iz denendi (tersine giriş, 1 mum gecikme, %70 ödeme, 10 $):

| Deneme | 20 Eki–19 Kas | 20 Kas–7 Ara |
|---|---|---|
| A gece sıçraması (00–02 TSİ) tersine, 5 dk | 213 / 136 (%61,0) | 66 / 43 (%60,6) |
| A aynı, 3 dk | 199 / 144 (%58,0) | 55 / 54 (%50,5) |
| B gündüz sıçraması tersine, 5 dk | 129 / 127 (%50,4) | 95 / 97 (%49,5) |
| C büyük kırılım mumu (> 2 ATR) tersine, 3 dk | 598 / 490 (%55,0) | 296 / 273 (%52,0) |

- Yalnızca A 5 dk iki dönemde de %60 civarında kaldı. Örtüşmesiz sayımda 170 doğru / 112 yanlış (%60,3);
  29 gecenin 22'si artıda; en çok GBPJPY 49/31, USDCHF 41/20, EURGBP 38/27, EURJPY 20/14.
- Bu, gece 00–02 TSİ'de yalnızca ~10 işlem/gece demek. ~20 satır denendiği için sonuç yeni veride doğrulanmalı.
- Büyük belirsizlik: Yahoo verisindeki gün dönümü sıçramaları kısmen kotasyon/spread genişlemesi olabilir.
  Pocket Option'ın o saatteki fiyatı aynı sıçramayı gösteriyor mu ve ödeme oranı kaç, bilinmiyor.
- Kural `binary/rollover_fade.py` ile sabitlendi; yalnızca 9 Aralık 2026 ve sonrası ileri test olarak sayılır.
  Geçme: ≥ 300 işlem ve %70 ödemenin başa başı (%58,8) üstünde p < 0,01.
- 8 Aralık gece gözlemi (kullanıcı, Pocket Option demo, ~00:00 TSİ): GBPJPY, USDCHF, EURGBP gerçek piyasa paritesi
  olarak o saatte **kapalı**. Avantajın büyük kısmı bu üç pariteden geliyordu; Pocket'ta bu saatte yalnızca OTC açık
  (OTC broker üretimi, bkz. 16c) → kural Pocket'ta şimdilik uygulanamaz. Hangi gerçek paritelerin açık olduğu sorulacak.

## 21. Ön kayıt: büyük haber kuralı (10 Aralık 2026)

Kural (bundan sonra değiştirilmez):
- Yalnızca TradeOS takvimindeki yüksek etkili açıklamalar (Haber Masası'nın her gün takip kurduğu olaylar).
- Açıklama dakikasında açılan 1 dk mum, o paritenin tipik dakikasının **≥ 25 katı** olmalı (`newsbar.py` ölçümü).
- Giriş: ilk mumun kapanışında, ilk mumun yönünde. Vade 2 dk (sonraki 2 mum). Doğru = 2 mum sonunda fiyat aynı yönde.
- Sayım yalnızca 10 Aralık 2026 16:30 TSİ (ABD TÜFE) ve sonrası. Geçme: ≥ 50 işlem ve %70 ödemenin başa başı
  (%58,8) üstünde p < 0,01.

Bu kural, takiplere bakıldıktan sonra fark edildi: 30 Kas–9 Ara takiplerinde ≥ 25 kat ilk mumlar 9 doğru / 2 yanlış,
5–10 kat olanlar 0 doğru / 2 yanlış / 1 eşit. Uyarı: takvimden bağımsız tüm gündüz ≥ 25 kat sıçramalarında
(20 Eki–8 Ara) aynı ölçüm 14 doğru / 16 yanlış verdi; kuralın avantajı varsa yalnızca takvimli haberlerden gelebilir.

## 22. Büyük haber geçmiş çalışması (hızlı yol, 10 Ara 2026)

`python -m binary.news_study --big --cache <önbellek> --out <csv>` — Dukascopy tik verisi, 2025 (seçim) / 2026 (sınav).
Kapsam: NFP (ayın ilk cuması) + CPI penceresi (ayın 10–15'i) 8:30 ET, tüm Fed kararları, BoC kararları.
İlk mumu ≥ 5 kat olan 111 (2025) + 91 (2026) parite-olay. Ölçüt: ilk mumun yönü, 1 mum gecikmeli giriş.

| Kural (5 dk) | 2025 | 2026 |
|---|---|---|
| Tümü takip | 49/62 (%44) | 47/44 (%52) |
| 25–50 kat takip | 17/12 (%59) | 18/10 (%64) |
| ≥25 kat + güçlü kapanış takip | 16/12 (%57) | 23/15 (%61) |
| 5–25 kat **ters** | 48/27 (%64) | 27/21 (%56) |
| ≥25 kat takip, **2 dk** (ön kayıtlı aday) | 21/15 (%58) | 21/21 (%50) |

Uyarılar: aynı gün USDJPY/USDCAD/USDCHF birlikte hareket ediyor, bağımsız örnek yılda ~20 gün.
Yalnız USDJPY'de tüm kurallar ~%50. Hiçbiri %70 ödemede başabaş olan %58,8'i iki yılda da anlamlı biçimde geçmiyor.
Sonuç: "girilebilir" kesin kural yok. Ön kayıtlı aday (≥25 kat, 2 dk) 2026'da tutmadı; ileri sayım yine de sürüyor.

## 23. Parite bazlı Pocket ödemesiyle yeniden sayım + 5 yeni gösterge (15 Ara 2026)

Kullanıcı isteği: başa baş sabit %58,8 değil, paritenin kendi ödemesinden (14 Ara 07:42 TSİ Pocket demo, tek okuma).
USDJPY %64 → %61,0 · USDCHF/USDCAD/AUDCAD %58 → %63,3 · EURJPY %78 → %56,2 · GBPJPY %53 → %65,4 · EURGBP %59 → %62,9.
Kod: `python -m binary.payout_recount --candles <klasör> --spikes <spikes.csv>` (yalnız 7 Pocket paritesi).

| Kural | Sonuç | İşlem ağırlıklı başa baş | 1 $ ile kâr |
|---|---|---|---|
| Haber takibi (≥5 kat, 2 mum) | 17/4/1 (%81) | %63,0 | +6,0 $ |
| Gece sıçraması tersine, 9 Ara+ | 22/9 (%71) | %62,0 | +4,4 $ |
| Gece sıçraması tersine, tüm geçmiş | 199/124 (%61,6) | %62,8 | −5,9 $ |
| Supertrend (10,3) 5 dk seçim / sınav | %50,8 / %51,1 | %61,8 | −585 / −429 $ |
| Heikin Ashi 3 dk | %49,2 / %49,1 | %62,3 | zarar |
| Fisher Transform (10) 3 dk | %49,4 / %49,6 | %62,3 | zarar |
| Hull MA (21) 5 dk | %50,1 / %49,9 | %62,2 | zarar |
| Ichimoku (9,26) 5 dk | %50,4 / %49,5 | %62,2 | zarar |
| Lab temel / F2a / F3a / F3c (29 Kas+) | %47,9 / %47,9 / %44,9 / %37,8 | ~%62 | zarar |
| Kural v3 (3 mum) | %49,5 | %62,1 | −551 $ |

Haber takibi parite bazlı: USDJPY 2/1 (1 eşit), USDCHF 3/1, USDCAD 6/1, AUDCAD 3/1, EURGBP 2/0, GBPJPY 1/0.
Sonuç: 5 yeni göstergenin hiçbiri yazı-turadan ayrılmıyor; 118 testin hiçbiri Bonferroni eşiğini (p < 0,00042) geçmiyor.
Gece sıçraması tersine tüm geçmişte ödeme farkıyla başa başın biraz altına düşüyor (GBPJPY %53 ödeme ile en çok zarar eden).
