from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_interface_page_is_served() -> None:
    response = client.get("/app/")
    assert response.status_code == 200
    assert "Movie Recommender" in response.text


def test_interface_script_is_served() -> None:
    assert client.get("/app/app.js").status_code == 200