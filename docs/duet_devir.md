# Claude Duet'e devir notu: Pocket Option araştırması (14 Aralık 2026)

Merhaba Duet. Ben Efe. Aşağıdaki çalışmayı bir Claude Code oturumu yürütüyor, sen de bana yardımcı olacaksın.
Bu notu oku ve hafızana al.

## Kesin kurallar
- İşlem AÇMA. Gerçek parayla da, demo hesapla da açma. İşlemleri ben kendim alırım.
- "Yukarı gider / aşağı gider" diye yön tahmini ya da işlem önerisi YAPMA.
- Şifre, Pocket Option oturum anahtarı ya da token İSTEME, KAYDETME.
- Önce doğru/yanlış sayısı, kâr sonra gelir. Sonuçları "X doğru / Y yanlış (%Z)" diye yaz.
- Uzun vadeli hedefim: 100 işlemde 80 doğru.
- Türkçe yaz. Saatleri Türkiye saatiyle (TSİ) ver.

## Ne yapıyoruz
Pocket Option'da 1–5 dakikalık ikili opsiyonlar (binary options) için gerçekten işe yarayan bir kural arıyoruz.
- Pariteler: USDJPY, USDCHF, USDCAD, EURJPY, GBPJPY, EURGBP, AUDCAD. OTC olmayan pariteler.
- Başa baş noktası: %85 ödemede %54 doğru, %70 ödemede %58,8 doğru.
- Yöntem: geçmişte bulunan kural önceden kayda alınır, sonra yalnızca yeni veride sayılır.
- Veri: Yahoo Finance 1 dakikalık mumlar. GitHub'da her gün toplanıyor.
- Ofis sayfası (her şey burada): https://claude.ai/artifact/68ew3g6P6SoM21SU3shGfQ

## Güncel sonuçlar (13–14 Aralık)
| Kural | Sonuç | Not |
|---|---|---|
| Haber takibi (büyük haberde ilk mumun yönü, 2 mum) | 13 doğru / 4 yanlış / 1 eşit (%76) | Az sayım (17) |
| Gece sıçraması tersine (00–02 TSİ, 5 dk) | 22 doğru / 9 yanlış (%71) | 2 gece. Pocket'ta gece açık AUDCAD+EURJPY: 8/5. GBPJPY, USDCHF, EURGBP gece kapalı |
| Aday ML | 609 doğru / 470 yanlış (%56,4) | Kararsız, onay şartını geçemedi |
| Büyük haber adayı (ilk mum ≥25 kat, 2 dk) | 0 / 0 | Henüz uygun haber olmadı |
| RSI+MACD, kural v3, kırılım senaryoları | Hepsi ~%50 | Yazı-tura, kullanılmıyor |

Büyük haber geçmiş çalışmasının sonucu: "girilebilir" diyebileceğimiz kesin bir kural yok.
- 5–25 kat mumlar: girilemez.
- 25 kattan büyük ve güçlü kapanan mumlar: sadece izleniyor.

## Haberler hakkında bilinenler
- Yönü haberin "iyi/kötü" olması belirlemez; açıklanan rakamın beklentiden farkı (sürpriz) belirler.
- Rakam açıklanmadan önce bilinemez. İlk 60 saniye en sert dakikadır.
- ABD verileri kışın 16:30 TSİ'de, yazın 15:30'da açıklanır. Fed kararı 22:00, Kanada Merkez Bankası 17:45.

## Bu hafta (TSİ)
- Pzt 14 Ara 16:30 Kanada enflasyonu (USDCAD, AUDCAD), DEV
- Sal 15 Ara 10:00 İngiltere işsizlik (GBPJPY, EURGBP), DEV · 16:30 ABD ÜFE
- Çar 16 Ara 10:00 İngiltere enflasyonu, DEV · 16:30 ABD perakende satışlar
- Per 17 Ara 15:00 BoE kararı · 16:15 ECB kararı, ikisi de DEV
- Cum 18 Ara 02:30 Japonya enflasyonu · 05:30 BoJ kararı, ikisi de DEV

## Claude Code oturumunun yaptıkları (sen yapma)
- Her sabah 04:13 TSİ: haber takvimini ofise yazar, haber saatlerine takip kurar.
- Her haberden 3 dk sonra: ilk mumu ölçer, doğru/yanlış sayar.
- Her akşam 21:47 TSİ: günlük veriyle tüm kuralları yeniden sayar. Veri gelmemişse veri toplama görevini başlatır.

## Senden istediklerim
1. Hafta içi her sabah 09:00'da bana o günün büyük haber saatlerini ve etkilenen pariteleri kısa mesajla bildir.
2. Her büyük haberden 5 dk önce "X dakika sonra [haber], [pariteler]" diye hatırlat.
3. Akşam 22:15'te ofis sayfasındaki "Skor" odasından doğru/yanlış sayılarını özetle. Okuyamıyorsan söyle.
4. Ben Pocket'tan ekran görüntüsü gönderirsem saklamama yardım et. Claude Code oturumu bunları Yahoo verisiyle karşılaştıracak.
   Bekleyen karşılaştırmalar: 9 Ara 22:00 USDJPY, 9 Ara 17:45 USDCAD, 8 Ara 06:30 AUDCAD, 4 Ara 16:30 USDJPY.
