from fastapi.testclient import TestClient

from app.main import app


def test_dashboard_page_loads() -> None:
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Clinical Context Dashboard" in response.text


def test_static_javascript_loads() -> None:
    client = TestClient(app)

    response = client.get("/static/app.js")

    assert response.status_code == 200
    assert "auth/token" in response.text

