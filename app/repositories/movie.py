from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Genre, Movie


def list_movies(
    db: Session,
    search: str | None,
    genre: str | None,
    year: int | None,
    page: int,
    size: int,
) -> tuple[list[Movie], int]:
    """Retorna uma página de filmes e o total que atende aos filtros."""
    filters = []
    if search:
        filters.append(Movie.title.icontains(search, autoescape=True))
    if genre:
        filters.append(Movie.genres.any(func.lower(Genre.name) == genre.lower()))
    if year is not None:
        filters.append(Movie.year == year)

    total = db.scalar(select(func.count()).select_from(Movie).where(*filters))
    query = (
        select(Movie)
        .where(*filters)
        .options(selectinload(Movie.genres))
        .order_by(Movie.title, Movie.id)
        .offset((page - 1) * size)
        .limit(size)
    )
    return list(db.scalars(query)), total or 0


def get_movie(db: Session, movie_id: int) -> Movie | None:
    return db.get(Movie, movie_id, options=[selectinload(Movie.genres)])


def list_genres(db: Session) -> list[Genre]:
    return list(db.scalars(select(Genre).order_by(Genre.name)))