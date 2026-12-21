import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Movie


@pytest.fixture(autouse=True)
def movie(db: Session) -> None:
    db.add(Movie(id=1, title="The Matrix", year=1999))
    db.commit()


def test_rate_and_update(client: TestClient, login) -> None:
    headers = login()

    client.put("/users/me/ratings/1", json={"score": 4}, headers=headers)
    client.put("/users/me/ratings/1", json={"score": 5}, headers=headers)
    body = client.get("/users/me/ratings", headers=headers).json()

    assert body["total"] == 1
    assert body["items"][0]["score"] == 5


def test_invalid_score(client: TestClient, login) -> None:
    response = client.put(
        "/users/me/ratings/1", json={"score": 3.3}, headers=login()
    )

    assert response.status_code == 422


def test_unknown_movie(client: TestClient, login) -> None:
    response = client.put(
        "/users/me/ratings/999", json={"score": 3}, headers=login()
    )

    assert response.status_code == 404


def test_users_cannot_touch_others_ratings(client: TestClient, login) -> None:
    ana = login()
    bia = login("bia@example.com")
    client.put("/users/me/ratings/1", json={"score": 4}, headers=ana)

    assert client.get("/users/me/ratings", headers=bia).json()["total"] == 0
    assert client.delete("/users/me/ratings/1", headers=bia).status_code == 404
    assert client.delete("/users/me/ratings/1", headers=ana).status_code == 204