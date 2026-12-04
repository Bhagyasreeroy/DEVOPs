import pytest

from app import CHAOS, app


@pytest.fixture
def client():
    CHAOS["error_rate"] = 0.0
    return app.test_client()


def test_index_reports_version(client):
    body = client.get("/").get_json()
    assert body["service"] == "cia3-app"
    assert "version" in body


def test_health(client):
    assert client.get("/health").get_json()["status"] == "ok"


def test_list_orders(client):
    resp = client.get("/api/orders")
    assert resp.status_code == 200
    assert len(resp.get_json()["orders"]) == 2


def test_create_order(client):
    assert client.post("/api/orders").status_code == 201


def test_metrics_exposed(client):
    client.get("/api/orders")
    text = client.get("/metrics").get_data(as_text=True)
    assert "app_requests_total" in text
    assert "app_info" in text
