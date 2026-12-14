import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, votes  # noqa: E402


def client():
    votes.clear()
    return app.test_client()


def test_home_page():
    r = client().get("/")
    assert r.status_code == 200
    assert b"Cats vs Dogs" in r.data


def test_health():
    assert client().get("/health").get_json()["status"] == "ok"


def test_vote_and_results():
    c = client()
    assert c.post("/vote/cat", json={}).status_code == 201
    c.post("/vote/dog", json={})
    c.post("/vote/dog", json={})
    data = c.get("/api/results").get_json()
    assert data["cats"] == 1 and data["dogs"] == 2


def test_invalid_vote():
    assert client().post("/vote/fish", json={}).status_code == 400


def test_cleanup_keeps_recent_votes():
    c = client()
    c.post("/vote/cat", json={})
    assert c.post("/api/maintenance/cleanup").get_json()["remaining"] == 1


def test_password_not_exposed():
    import app as module
    module.DB_PASSWORD = "s3cr3t-value"
    body = client().get("/config").data
    assert b"s3cr3t-value" not in body and b"hidden" in body


def test_metrics():
    r = client().get("/metrics")
    assert b"app_votes_total" in r.data
