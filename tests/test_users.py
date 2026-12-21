from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Genre

USER = {"name": "Ana", "email": "ana@example.com", "password": "senha-segura-123"}


def test_register_hides_password(client: TestClient) -> None:
    response = client.post("/auth/register", json=USER)

    assert response.status_code == 201
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_duplicate_email(client: TestClient) -> None:
    client.post("/auth/register", json=USER)
    response = client.post(
        "/auth/register", json={**USER, "email": "ANA@example.com"}
    )

    assert response.status_code == 409


def test_wrong_password(client: TestClient) -> None:
    client.post("/auth/register", json=USER)
    response = client.post(
        "/auth/login", data={"username": USER["email"], "password": "errada-123"}
    )

    assert response.status_code == 401


def test_profile_requires_token(client: TestClient) -> None:
    assert client.get("/users/me").status_code == 401


def test_update_and_delete_account(client: TestClient, login) -> None:
    headers = login()

    response = client.patch("/users/me", json={"name": "Ana Lima"}, headers=headers)
    assert response.json()["name"] == "Ana Lima"

    assert client.delete("/users/me", headers=headers).status_code == 204
    assert client.get("/users/me", headers=headers).status_code == 401


def test_favorite_genres(client: TestClient, db: Session, login) -> None:
    db.add(Genre(id=1, name="Drama"))
    db.commit()
    headers = login()

    client.put("/users/me/genres", json={"genre_ids": [1]}, headers=headers)
    response = client.get("/users/me/genres", headers=headers)
    invalid = client.put(
        "/users/me/genres", json={"genre_ids": [99]}, headers=headers
    )

    assert response.json() == [{"id": 1, "name": "Drama"}]
    assert invalid.status_code == 404