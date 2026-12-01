
import os, tempfile, pytest
os.environ["PYTEST_RUNNING"]="1"
import app as appmod

@pytest.fixture()
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd); os.unlink(path)
    appmod.app.config["DATABASE"]=path
    appmod.init_db(path)
    appmod.app.config["TESTING"]=True
    with appmod.app.test_client() as c:
        yield c
    if os.path.exists(path): os.unlink(path)

def test_health(client):
    r=client.get("/health"); assert r.status_code==200; assert r.get_json()["status"]=="ok"

def test_create_ticket(client):
    r=client.post("/tickets", data={"title":"Test Talebi","description":"Açıklama","customer_name":"Yusuf Uzun","customer_email":"yusuf@ornek.com","category":"Teknik","priority":"Yüksek"}, follow_redirects=True)
    assert r.status_code==200; assert b"Test Talebi" in r.data

def test_create_ticket_validation(client):
    r=client.post("/tickets", data={"title":"","description":"","customer_name":"","customer_email":""})
    assert r.status_code==400

def test_list_filter_and_search(client):
    client.post("/tickets", data={"title":"Fatura Sorunu","description":"x","customer_name":"Ali","customer_email":"a@ornek.com","category":"Fatura","priority":"Orta"})
    r=client.get("/?q=Fatura"); assert b"Fatura Sorunu" in r.data
    r=client.get("/?status=Açık"); assert r.status_code==200

def test_update_status_and_comment(client):
    client.post("/tickets", data={"title":"Güncellenecek","description":"x","customer_name":"Ayşe","customer_email":"a@ornek.com","category":"Teknik","priority":"Orta"})
    r=client.post("/tickets/1/update", data={"status":"Çözüldü","priority":"Düşük","assigned_to":"Yusuf Uzun"}, follow_redirects=True)
    assert r.status_code==200; assert "Çözüldü" in r.get_data(as_text=True)
    r=client.post("/tickets/1/comment", data={"author":"Destek","text":"Çözüm notu eklendi"}, follow_redirects=True)
    assert "Çözüm notu eklendi" in r.get_data(as_text=True)

def test_api_and_stats(client):
    r=client.get("/api/tickets"); assert r.status_code==200; assert isinstance(r.get_json(), list)
    r=client.get("/api/stats"); assert r.status_code==200; assert "total" in r.get_json()
