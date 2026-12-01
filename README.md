# 🎧 Müşteri Destek Talep Sistemi — YZM6443

**Öğrenci:** Yusuf Uzun — **No:** 2304040298 — **Proje:** 13. Müşteri Destek Talep Sistemi  
**Ders:** YZM6443 Modern Yazılım Mühendisliği: Bulut ve DevOps — 2026-2027 Güz  
**Stack:** Python 3.11 + Flask + SQLite • Docker • GitHub Actions CI/CD • Render (planlanan PaaS)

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
- FR6: `/health` her zaman `{"status":"ok"}` döner, Docker HEALTHCHECK bunu kullanır.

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
- GitHub Repo: `Project_Links.txt` dosyasına bakın (push sonrası doldurun)
- Kanban Board: `Project_Links.txt` + `kanban/kanban_tasks.csv`
- Cloud App (Render): `Project_Links.txt`

## Proje Yapısı
```
app.py  templates/  static/  tests/  docs/architecture.md
Dockerfile  render.yaml  .github/workflows/ci.yml  kanban/
```

## Mevcut durum ve sınırlar
01.12.2026 tarihinde yerel testlerde 6 test başarılıdır. GitHub CI, Docker ve bulut dağıtımı ayrıca doğrulanmalıdır. SQLite yerel dosya kullanır; kalıcı disk olmadan bulutta yeniden dağıtım veya yeniden başlatma sonrasında veriler kaybolabilir. Uygulama eğitim amaçlıdır; kimlik doğrulama içermez ve gerçek kişisel verilerle kullanılmamalıdır.
