from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Kiểm tra cổng /health luôn trả về 200 OK."""
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "server" in data


def test_homepage_loads():
    """Kiểm tra trang chủ Săn vé Concert tải thành công."""
    res = client.get("/")
    assert res.status_code == 200
    assert "NEON PULSE WORLD TOUR" in res.text


def test_book_vip_ticket():
    """Kiểm tra đặt vé VIP thành công và trả về mã vé CONCERT-."""
    res = client.post("/api/book", json={"zone": "vip", "buyer": "CI Bot"})
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["ticket_code"].startswith("CONCERT-")
    assert data["buyer"] == "CI Bot"
