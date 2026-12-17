from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_homepage():
    response = client.get("/")
    assert response.status_code == 200
    assert "Tool-Calling Assistant" in response.text
