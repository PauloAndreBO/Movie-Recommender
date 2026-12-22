from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Movie, Rating
from app.services.rating_importer import import_ratings


def test_import_ratings_is_idempotent_and_skips_unknown_movies(
    db: Session, tmp_path: Path
) -> None:
    db.add_all([Movie(id=1, title="A", year=1999), Movie(id=2, title="B", year=2000)])
    db.commit()
    (tmp_path / "ratings.csv").write_text(
        "userId,movieId,rating,timestamp\n"
        "1,1,4.0,100\n1,2,3.5,200\n2,1,5.0,300\n2,99,2.0,400\n",
        encoding="utf-8",
    )

    assert import_ratings(db, tmp_path) == (2, 3)
    assert import_ratings(db, tmp_path) == (0, 0)
    assert db.scalar(select(func.count()).select_from(Rating)) == 3


def test_imported_users_cannot_log_in(
    client: TestClient, db: Session, tmp_path: Path
) -> None:
    db.add(Movie(id=1, title="A", year=1999))
    db.commit()
    (tmp_path / "ratings.csv").write_text(
        "userId,movieId,rating,timestamp\n1,1,4.0,100\n", encoding="utf-8"
    )
    import_ratings(db, tmp_path)

    response = client.post(
        "/auth/login",
        data={"username": "movielens-1@movielens.invalid", "password": "qualquer-123"},
    )

    assert response.status_code == 401