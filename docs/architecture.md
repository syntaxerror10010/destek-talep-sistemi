# Mimari ve Veri Modeli

Uygulama tek bir Flask servisidir. Tarayıcının gönderdiği istekleri `app.py` işler. Jinja şablonları HTML, API uç noktaları JSON üretir. Talepler ve yorumlar SQLite dosyasında saklanır.

| Tablo | Temel alanlar |
| --- | --- |
| `tickets` | `id`, başlık, açıklama, müşteri adı ve e-posta, kategori, öncelik, durum, atanan kişi, oluşturma ve güncelleme zamanı |
| `comments` | `id`, `ticket_id`, yazar, metin ve oluşturma zamanı |

Bir talebin birden çok yorumu olabilir. `comments.ticket_id`, `tickets.id` alanına başvurur. Sorgular parametreli çalışır. Geliştirme ve demo ortamında müşteri bilgileri örnek veridir.

## İş akışları

- F1. Form doğrulanır, talep `Açık` durumuyla oluşturulur ve detay sayfası açılır.
- F2. Arama metni, kategori, durum ve öncelik filtreleri liste sorgusuna uygulanır.
- F3. Durum, öncelik ve atama güncellenir.
- F4. Yorum veya çözüm notu talep detayında listelenir.
- F5. Özet sayaçları, `/api/stats`, `/health` ve uygulama günlükleri izlemeyi sağlar.

## DevOps ve PaaS

GitHub Actions, push ve pull request olaylarında altı testi çalıştırır. Docker işi imajı oluşturur, konteyneri başlatır ve `/health` yanıtını doğrular. PythonAnywhere canlı servisi `main` dalından klonlanan kodu Python 3.11 ve uWSGI ile çalıştırır. Bir sürümü dağıtmak için ilgili commit alınır ve PythonAnywhere Web panelinde uygulama yeniden yüklenir. SQLite dosyası `DATABASE_PATH` ile sunucudaki kaynak kod klasörünün dışına alınmıştır.
