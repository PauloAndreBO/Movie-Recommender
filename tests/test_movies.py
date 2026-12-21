from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.services.importer import import_movies, parse_title


@pytest.fixture
def dataset(tmp_path: Path) -> Path:
    (tmp_path / "movies.csv").write_text(
        "movieId,title,genres\n"
        '1,"Matrix, The (1999)",Action|Sci-Fi\n'
        "2,Toy Story (1995),Animation|Comedy\n"
        "3,Sem Ano,(no genres listed)\n",
        encoding="utf-8",
    )
    (tmp_path / "links.csv").write_text(
        "movieId,imdbId,tmdbId\n1,133093,603\n2,114709,862\n3,1,\n",
        encoding="utf-8",
    )
    return tmp_path


def test_parse_title() -> None:
    assert parse_title("Matrix, The (1999)") == ("The Matrix", 1999)
    assert parse_title("Sem Ano") == ("Sem Ano", None)


def test_import_does_not_duplicate(db: Session, dataset: Path) -> None:
    assert import_movies(db, dataset) == 3
    assert import_movies(db, dataset) == 0


def test_search_and_filters(client: TestClient, db: Session, dataset: Path) -> None:
    import_movies(db, dataset)

    response = client.get(
        "/movies", params={"search": "matrix", "genre": "sci-fi", "year": 1999}
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["title"] == "The Matrix"


def test_pagination(client: TestClient, db: Session, dataset: Path) -> None:
    import_movies(db, dataset)

    body = client.get("/movies", params={"page": 2, "size": 2}).json()

    assert body["total"] == 3
    assert len(body["items"]) == 1


def test_genres(client: TestClient, db: Session, dataset: Path) -> None:
    import_movies(db, dataset)

    names = [genre["name"] for genre in client.get("/genres").json()]

    assert names == ["Action", "Animation", "Comedy", "Sci-Fi"]


def test_movie_not_found(client: TestClient) -> None:
    assert client.get("/movies/999").status_code == 404