from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_and_redirect():
    response = client.post("/api/urls", json={"url": "https://example.com"})
    assert response.status_code == 201
    data = response.json()
    assert data["short_code"]
    assert data["clicks"] == 0

    short_code = data["short_code"]
    redirect = client.get(f"/{short_code}")
    assert len(redirect.history) == 1
    assert redirect.history[0].status_code == 307
    assert redirect.history[0].headers["location"] == "https://example.com"
