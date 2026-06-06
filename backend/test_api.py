import importlib
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def create_test_client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_urls.db"
    monkeypatch.setenv("URL_SHORTENER_DB", str(db_file))

    import database
    import main

    importlib.reload(database)
    importlib.reload(main)

    from database import init_db

    init_db()
    return TestClient(main.app)


def test_create_url_and_redirect(tmp_path, monkeypatch):
    client = create_test_client(tmp_path, monkeypatch)

    response = client.post("/api/urls", json={"url": "https://example.com"})
    assert response.status_code == 201
    data = response.json()
    assert data["short_code"]
    assert data["clicks"] == 0
    assert data["original_url"] == "https://example.com"

    redirect = client.get(f"/{data['short_code']}", allow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == "https://example.com"


def test_create_url_invalid_url(tmp_path, monkeypatch):
    client = create_test_client(tmp_path, monkeypatch)

    response = client.post("/api/urls", json={"url": "not-a-url"})
    assert response.status_code == 422
    assert "detail" in response.json()


def test_list_urls_returns_entries(tmp_path, monkeypatch):
    client = create_test_client(tmp_path, monkeypatch)

    client.post("/api/urls", json={"url": "https://example.com"})
    client.post("/api/urls", json={"url": "https://fastapi.tiangolo.com"})

    response = client.get("/api/urls")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) == 2


def test_analytics_includes_total_clicks_and_last_accessed(tmp_path, monkeypatch):
    client = create_test_client(tmp_path, monkeypatch)

    response = client.post("/api/urls", json={"url": "https://example.com"})
    url_id = response.json()["id"]
    short_code = response.json()["short_code"]

    client.get(f"/{short_code}")
    analytics = client.get(f"/api/urls/{url_id}/analytics")

    assert analytics.status_code == 200
    body = analytics.json()
    assert body["total_clicks"] == 1
    assert body["last_accessed"] is not None
    assert isinstance(body["click_history"], list)


def test_redirect_not_found(tmp_path, monkeypatch):
    client = create_test_client(tmp_path, monkeypatch)

    response = client.get("/not-a-code")
    assert response.status_code == 404
