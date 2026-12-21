from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Genre, Movie
from app.services.tag_importer import import_tags


@pytest.fixture(autouse=True)
def catalog(db: Session) -> None:
    action, scifi = Genre(id=1, name="Action"), Genre(id=2, name="Sci-Fi")
    romance = Genre(id=3, name="Romance")
    db.add_all(
        [
            Movie(id=1, title="The Matrix", year=1999, genres=[action, scifi]),
            Movie(id=2, title="Matrix Reloaded", year=2003, genres=[action, scifi]),
            Movie(id=3, title="Romance A", year=1995, genres=[romance]),
            Movie(id=4, title="Romance B", year=1996, genres=[romance]),
        ]
    )
    db.commit()


def test_similar(client: TestClient) -> None:
    body = client.get("/movies/1/similar").json()

    assert body[0]["movie"]["id"] == 2
    assert all(item["movie"]["id"] != 1 for item in body)


def test_similar_unknown_movie(client: TestClient) -> None:
    assert client.get("/movies/999/similar").status_code == 404


def test_recommendations_from_ratings(client: TestClient, login) -> None:
    headers = login()
    client.put("/users/me/ratings/1", json={"score": 5}, headers=headers)

    body = client.get("/users/me/recommendations", headers=headers).json()

    assert body[0]["movie"]["id"] == 2
    assert "The Matrix" in body[0]["reason"]
    assert all(item["movie"]["id"] != 1 for item in body)


def test_recommendations_without_data(client: TestClient, login) -> None:
    response = client.get("/users/me/recommendations", headers=login())

    assert response.json() == []


def test_recommendations_from_genres(client: TestClient, login) -> None:
    headers = login()
    client.put("/users/me/genres", json={"genre_ids": [3]}, headers=headers)

    body = client.get("/users/me/recommendations", headers=headers).json()

    assert {item["movie"]["id"] for item in body} == {3, 4}


def test_import_tags(db: Session, tmp_path: Path) -> None:
    (tmp_path / "tags.csv").write_text(
        "userId,movieId,tag,timestamp\n1,1,Cyberpunk,0\n2,1,cyberpunk,0\n",
        encoding="utf-8",
    )

    assert import_tags(db, tmp_path) == 1
    assert import_tags(db, tmp_path) == 0