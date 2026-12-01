
"""
Müşteri Destek Talep Sistemi - YZM6443
Yusuf Uzun - 2304040298 - 13. Müşteri Destek Talep Sistemi
Flask + SQLite, tek dosya, bağımlılık: Flask only (test için pytest)
Fonksiyonlar:
  F1 Talep Oluşturma
  F2 Listeleme / Filtreleme / Arama
  F3 Durum + Atama + Öncelik Güncelleme
  F4 Yorum / Çözüm Notu
  F5 Dashboard / İstatistik + Health + Logging
"""
import sqlite3, os, logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, redirect, url_for, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "destek.db"))
app = Flask(__name__)
app.config["DATABASE"] = DB_PATH

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("destek")

CATEGORIES = ["Teknik", "Fatura", "Hesap", "Diğer"]
PRIORITIES = ["Düşük", "Orta", "Yüksek", "Kritik"]
STATUSES = ["Açık", "İnceleniyor", "Çözüldü", "Kapalı"]

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db(db_path=None):
    path = db_path or app.config["DATABASE"]
    con = sqlite3.connect(path)
    con.executescript("""
    CREATE TABLE IF NOT EXISTS tickets (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      description TEXT NOT NULL,
      customer_name TEXT NOT NULL,
      customer_email TEXT NOT NULL,
      category TEXT NOT NULL DEFAULT 'Teknik',
      priority TEXT NOT NULL DEFAULT 'Orta',
      status TEXT NOT NULL DEFAULT 'Açık',
      assigned_to TEXT DEFAULT 'Atanmadı',
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS comments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      ticket_id INTEGER NOT NULL,
      author TEXT NOT NULL,
      text TEXT NOT NULL,
      created_at TEXT NOT NULL,
      FOREIGN KEY(ticket_id) REFERENCES tickets(id) ON DELETE CASCADE
    );
    """)
    con.commit(); con.close()

def seed_if_empty():
    con = sqlite3.connect(app.config["DATABASE"])
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM tickets")
    if cur.fetchone()[0]==0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        samples = [
            ("Giriş yapamıyorum","Şifremi sıfırlamama rağmen giriş yapamıyorum.","Elif Demir","elif@ornek.com","Hesap","Yüksek","İnceleniyor","Yusuf Uzun"),
            ("Fatura iki kez çekildi","Kasım faturası kartımdan iki kez çekilmiş görünüyor.","Mert Kaya","mert@ornek.com","Fatura","Kritik","Açık","Atanmadı"),
            ("Mobil uygulamada donma","Talep listesi açılırken uygulama 5 sn donuyor.","Zeynep Arslan","zeynep@ornek.com","Teknik","Orta","Açık","Atanmadı"),
        ]
        for t,d,n,e,c,p,s,a in samples:
            cur.execute("INSERT INTO tickets (title,description,customer_name,customer_email,category,priority,status,assigned_to,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?)",(t,d,n,e,c,p,s,a,now,now))
        con.commit()
    con.close()

# init on import (safe for tests: they override DATABASE)
if not os.environ.get("PYTEST_RUNNING"):
    init_db()
    try: seed_if_empty()
    except Exception as e: logger.warning(f"seed atlandı: {e}")

def row_to_dict(r):
    return dict(r) if r else None

@app.route("/health")
def health():
    logger.info("health check ok")
    return jsonify({"status":"ok","service":"destek-talep-sistemi","time":datetime.now().isoformat()}), 200

@app.route("/api/stats")
def api_stats():
    db=get_db()
    total=db.execute("SELECT COUNT(*) c FROM tickets").fetchone()["c"]
    by_status={r["status"]:r["c"] for r in db.execute("SELECT status, COUNT(*) c FROM tickets GROUP BY status")}
    by_priority={r["priority"]:r["c"] for r in db.execute("SELECT priority, COUNT(*) c FROM tickets GROUP BY priority")}
    open_count=by_status.get("Açık",0)+by_status.get("İnceleniyor",0)
    return jsonify({"total":total,"by_status":by_status,"by_priority":by_priority,"open":open_count})

@app.route("/api/tickets")
def api_tickets():
    db=get_db()
    rows=db.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    return jsonify([row_to_dict(r) for r in rows])

@app.route("/")
def index():
    db=get_db()
    q=request.args.get("q","").strip()
    status=request.args.get("status","")
    priority=request.args.get("priority","")
    category=request.args.get("category","")
    sql="SELECT * FROM tickets WHERE 1=1"
    params=[]
    if q:
        sql+=" AND (title LIKE ? OR description LIKE ? OR customer_name LIKE ?)"
        params+= [f"%{q}%"]*3
    if status:
        sql+=" AND status=?"; params.append(status)
    if priority:
        sql+=" AND priority=?"; params.append(priority)
    if category:
        sql+=" AND category=?"; params.append(category)
    sql+=" ORDER BY id DESC"
    tickets=db.execute(sql,params).fetchall()
    total=db.execute("SELECT COUNT(*) c FROM tickets").fetchone()["c"]
    by_status={r["status"]:r["c"] for r in db.execute("SELECT status, COUNT(*) c FROM tickets GROUP BY status")}
    stats={"total":total,"acik":by_status.get("Açık",0),"inceleniyor":by_status.get("İnceleniyor",0),"cozuldu":by_status.get("Çözüldü",0),"kapali":by_status.get("Kapalı",0)}
    logger.info(f"list tickets q={q} status={status} count={len(tickets)}")
    return render_template("index.html", tickets=tickets, stats=stats, q=q, status=status, priority=priority, category=category,
                           statuses=STATUSES, priorities=PRIORITIES, categories=CATEGORIES)

@app.route("/tickets", methods=["POST"])
def create_ticket():
    title=request.form.get("title","").strip()
    description=request.form.get("description","").strip()
    customer_name=request.form.get("customer_name","").strip()
    customer_email=request.form.get("customer_email","").strip()
    category=request.form.get("category","Teknik")
    priority=request.form.get("priority","Orta")
    if not title or not description or not customer_name or not customer_email:
        return "Tüm zorunlu alanları doldurun: başlık, açıklama, ad, e-posta", 400
    if category not in CATEGORIES: category="Teknik"
    if priority not in PRIORITIES: priority="Orta"
    if "@" not in customer_email: return "Geçerli bir e-posta girin", 400
    now=datetime.now().strftime("%Y-%m-%d %H:%M")
    db=get_db()
    cur=db.execute("INSERT INTO tickets (title,description,customer_name,customer_email,category,priority,status,assigned_to,created_at,updated_at) VALUES (?,?,?,?,?,'Açık','Atanmadı',?,?)",(title,description,customer_name,customer_email,category,priority,now,now))
    db.commit()
    logger.info(f"ticket created id={cur.lastrowid} title={title}")
    return redirect(url_for("detail", ticket_id=cur.lastrowid))

@app.route("/tickets/<int:ticket_id>")
def detail(ticket_id):
    db=get_db()
    t=db.execute("SELECT * FROM tickets WHERE id=?",(ticket_id,)).fetchone()
    if not t: return "Talep bulunamadı", 404
    comments=db.execute("SELECT * FROM comments WHERE ticket_id=? ORDER BY id ASC",(ticket_id,)).fetchall()
    return render_template("detail.html", t=t, comments=comments, statuses=STATUSES, priorities=PRIORITIES)

@app.route("/tickets/<int:ticket_id>/update", methods=["POST"])
def update_ticket(ticket_id):
    db=get_db()
    t=db.execute("SELECT * FROM tickets WHERE id=?",(ticket_id,)).fetchone()
    if not t: return "Talep bulunamadı", 404
    status=request.form.get("status", t["status"])
    priority=request.form.get("priority", t["priority"])
    assigned_to=request.form.get("assigned_to", t["assigned_to"]).strip() or "Atanmadı"
    if status not in STATUSES: status=t["status"]
    if priority not in PRIORITIES: priority=t["priority"]
    now=datetime.now().strftime("%Y-%m-%d %H:%M")
    db.execute("UPDATE tickets SET status=?, priority=?, assigned_to=?, updated_at=? WHERE id=?",(status,priority,assigned_to,now,ticket_id))
    db.commit()
    logger.info(f"ticket {ticket_id} updated status={status} priority={priority} assigned={assigned_to}")
    return redirect(url_for("detail", ticket_id=ticket_id))

@app.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
def add_comment(ticket_id):
    db=get_db()
    t=db.execute("SELECT * FROM tickets WHERE id=?",(ticket_id,)).fetchone()
    if not t: return "Talep bulunamadı", 404
    author=request.form.get("author","").strip() or "Destek Ekibi"
    text=request.form.get("text","").strip()
    if not text: return "Yorum boş olamaz", 400
    now=datetime.now().strftime("%Y-%m-%d %H:%M")
    db.execute("INSERT INTO comments (ticket_id,author,text,created_at) VALUES (?,?,?,?)",(ticket_id,author,text,now))
    db.commit()
    logger.info(f"comment added ticket={ticket_id} author={author}")
    return redirect(url_for("detail", ticket_id=ticket_id))

if __name__=="__main__":
    port=int(os.environ.get("PORT",5000))
    app.run(host="0.0.0.0", port=port, debug=False)
# F4: Yorum / Cozum Notu - feature branch
