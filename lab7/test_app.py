from app import app, add


def test_add():
    assert add(2, 3) == 5


def test_index():
    resp = app.test_client().get("/")
    assert resp.status_code == 200
    assert b"Lab 7" in resp.data


def test_health():
    resp = app.test_client().get("/health")
    assert resp.get_json()["status"] == "ok"
