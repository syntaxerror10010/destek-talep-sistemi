# Mimari ve Veri Modeli — Müşteri Destek Talep Sistemi
## Mimari (Monolit, 3 Katman)
Tarayici -> Flask (app.py) -> templates + static -> sqlite3 -> destek.db
Neden: Kucuk, tek imajda tasinan, Render PaaS'ta sorunsuz calisan uygulama. Harici DB yok.
## Veri Modeli
tickets: id PK, title, description, customer_name, customer_email, category, priority, status, assigned_to, created_at, updated_at
comments: id PK, ticket_id FK -> tickets(id) CASCADE, author, text, created_at
Iliski: 1 talep -> N yorum.
## Akislar
F1 Form -> dogrulama -> INSERT -> detay. F2 Query param -> WHERE birlestirme -> ORDER BY id DESC. F3 Detay -> UPDATE. F4 Yorum -> INSERT. F5 /health + /api/stats + logging.
## DevOps Akisi
Git push -> GitHub Actions (pytest) -> Docker build test -> Render auto-deploy (main) -> /health -> Render Logs + /api/stats
## Guvenlik
Parametreli sorgular. Kimlik dogrulama ders kapsami disi. Secret yok, DB repo'ya eklenmez.
