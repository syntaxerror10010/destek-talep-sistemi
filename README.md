# 🎧 Müşteri Destek Talep Sistemi — YZM6443

**Öğrenci:** Yusuf Uzun — **No:** 2304040298 — **Proje:** 13. Müşteri Destek Talep Sistemi  
**Ders:** YZM6443 Modern Yazılım Mühendisliği: Bulut ve DevOps — 2026-2027 Güz  
**Stack:** Python 3.11, Flask, SQLite, Docker, GitHub Actions ve PythonAnywhere.

## 5 Temel Fonksiyon
| # | Fonksiyon | Nerede |
|---|---|---|
| F1 | Talep Oluşturma | Ana sayfa formu → `POST /tickets` |
| F2 | Listeleme / Filtreleme / Arama | Ana sayfa, `?q=&status=&priority=&category=` |
| F3 | Durum + Atama + Öncelik Güncelleme | Detay sayfası → `POST /tickets/<id>/update` |
| F4 | Yorum / Çözüm Notu | Detay sayfası → `POST /tickets/<id>/comment` |
| F5 | Dashboard / İstatistik + Health + Logging | Ana sayfa istatistik, `GET /health`, `GET /api/stats`, loglar |

## Fonksiyonel Gereksinimler
- FR1: Başlık, açıklama, ad, e-posta zorunlu; e-posta `@` içermeli, boş kayıt 400 döner.
- FR2: Kategori: Teknik / Fatura / Hesap / Diğer. Öncelik: Düşük / Orta / Yüksek / Kritik. Durum: Açık / İnceleniyor / Çözüldü / Kapalı.
- FR3: Yeni talep varsayılan `Açık` + `Atanmadı` olarak açılır.
- FR4: Filtreler birbiriyle birleşir (arama + durum + öncelik + kategori).
- FR5: Yorum boş olamaz, her yorum talebe bağlıdır.
- FR6: `/health` uygulama çalışırken HTTP 200 ve `status: ok` döndürür. Docker HEALTHCHECK bu uç noktayı kullanır.

## Kurulum ve Çalıştırma
```bash
git clone https://github.com/syntaxerror10010/destek-talep-sistemi.git
cd destek-talep-sistemi
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
# http://localhost:5000
```

## Test
```bash
pytest -v
# 6 test: health, create, validation, list/filter/search, update+comment, api+stats
```

## Docker
```bash
docker build -t destek-talep-sistemi .
docker run -p 5000:5000 destek-talep-sistemi
# http://localhost:5000/health
```

## API
- `GET /health` → sağlık
- `GET /api/tickets` → tüm talepler JSON
- `GET /api/stats` → toplam, duruma ve önceliğe göre sayı

## Bağlantılar
- [Canlı uygulama](https://ysffuznn.pythonanywhere.com/)
- [Bulut sağlık kontrolü](https://ysffuznn.pythonanywhere.com/health) ve [istatistik API'si](https://ysffuznn.pythonanywhere.com/api/stats)
- [GitHub Projects panosu](https://github.com/users/syntaxerror10010/projects/2) ve [GitHub Actions](https://github.com/syntaxerror10010/destek-talep-sistemi/actions)

## Bulut dağıtımı ve izleme
PythonAnywhere Beginner planında GitHub'ın `main` dalı klonlandı. Python 3.11 ortamına `requirements.txt` kuruldu ve WSGI giriş noktası `from app import app as application` ile Flask'a bağlandı. Bir sürüm dağıtmak için ilgili commit alınır ve PythonAnywhere Web panelinden **Reload** çalıştırılır. GitHub Actions testleri ve Docker kontrolü ayrı bir iş akışında çalışır.

Canlı ortamda sağlık yanıtı ve [örnek talep](https://ysffuznn.pythonanywhere.com/tickets/4) doğrulandı. Talep açılışı, durum değişikliği ve çözüm notu PythonAnywhere Web panelinin uygulama günlüklerinde gözlemlendi.

## Proje Yapısı
```
app.py  templates/  static/  tests/  docs/architecture.md
Dockerfile  render.yaml  .github/workflows/ci.yml  kanban/
```

## Mevcut durum ve sınırlar
6 otomatik test geçti ve CI çalışan Docker konteynerinin `/health` yanıtını doğruladı. Canlı uygulamada SQLite verisi sunucuda kaynak klasörün dışında saklanır. Hosting hesabı veya veri dosyası silinirse veriler kaybolur. Uygulama eğitim amaçlıdır ve örnek verilerle kullanılır. PythonAnywhere ücretsiz web uygulamasının süresi hesap panelinden aylık olarak uzatılır.
