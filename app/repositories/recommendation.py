from datetime import datetime

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Genre, Movie, MovieTag, Rating
from app.models.movie import movie_genres


def genre_term(name: str) -> str:
    return f"genero:{name.lower()}"


def catalog_signature(db: Session) -> tuple[int, int, int]:
    """Contagens baratas que mudam quando filmes, gêneros ou tags mudam."""
    return (
        db.scalar(select(func.count()).select_from(Movie)) or 0,
        db.scalar(select(func.count()).select_from(MovieTag)) or 0,
        db.scalar(select(func.count()).select_from(movie_genres)) or 0,
    )


def ratings_signature(db: Session) -> tuple[int, datetime | None]:
    """Muda quando uma avaliação é criada, alterada ou removida."""
    count, latest = db.execute(
        select(func.count(Rating.id), func.max(Rating.updated_at))
    ).one()
    return count, latest


def load_documents(db: Session) -> dict[int, list[str]]:
    """Características de cada filme, na forma de lista de termos."""
    documents: dict[int, list[str]] = {}
    for movie_id, year in db.execute(select(Movie.id, Movie.year)):
        documents[movie_id] = [f"decada:{year // 10 * 10}"] if year else []

    genre_query = select(movie_genres.c.movie_id, Genre.name).join(
        Genre, Genre.id == movie_genres.c.genre_id
    )
    for movie_id, name in db.execute(genre_query):
        documents[movie_id].append(genre_term(name))

    for movie_id, tag in db.execute(select(MovieTag.movie_id, MovieTag.tag)):
        documents[movie_id].append(f"tag:{tag}")

    return documents


def load_interactions(db: Session) -> pd.DataFrame:
    """Todas as avaliações, no formato usado pelo recomendador colaborativo."""
    rows = db.execute(select(Rating.user_id, Rating.movie_id, Rating.score)).all()
    return pd.DataFrame(
        [tuple(row) for row in rows], columns=["userId", "movieId", "rating"]
    )


def get_user_ratings(db: Session, user_id: int) -> list[Rating]:
    query = (
        select(Rating)
        .where(Rating.user_id == user_id)
        .options(selectinload(Rating.movie))
    )
    return list(db.scalars(query))


def get_movies(db: Session, movie_ids: list[int]) -> dict[int, Movie]:
    query = (
        select(Movie)
        .where(Movie.id.in_(movie_ids))
        .options(selectinload(Movie.genres))
    )
    return {movie.id: movie for movie in db.scalars(query)}