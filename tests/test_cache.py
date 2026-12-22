import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Genre, Movie
from app.repositories import recommendation as repository


@pytest.fixture
def load_calls(db: Session, monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Cria um catálogo pequeno e conta quantas vezes o modelo é montado."""
    scifi = Genre(id=1, name="Sci-Fi")
    db.add_all(
        [
            Movie(id=1, title="The Matrix", year=1999, genres=[scifi]),
            Movie(id=2, title="Matrix Reloaded", year=2003, genres=[scifi]),
        ]
    )
    db.commit()

    calls: list[int] = []
    original = repository.load_documents

    def counting(session: Session) -> dict[int, list[str]]:
        calls.append(1)
        return original(session)

    monkeypatch.setattr(repository, "load_documents", counting)
    return calls


def test_model_is_built_once(client: TestClient, load_calls: list[int]) -> None:
    first = client.get("/movies/1/similar").json()
    second = client.get("/movies/1/similar").json()

    assert first == second
    assert len(load_calls) == 1


def test_cache_refreshes_when_catalog_changes(
    client: TestClient, db: Session, load_calls: list[int]
) -> None:
    client.get("/movies/1/similar")
    db.add(Movie(id=3, title="Matrix Revolutions", year=2003))
    db.commit()
    client.get("/movies/1/similar")

    assert len(load_calls) == 2