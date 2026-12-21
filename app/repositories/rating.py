from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Movie, Rating


def get_rating(db: Session, user_id: int, movie_id: int) -> Rating | None:
    return db.scalar(
        select(Rating).where(Rating.user_id == user_id, Rating.movie_id == movie_id)
    )


def list_ratings(
    db: Session, user_id: int, page: int, size: int
) -> tuple[list[Rating], int]:
    """Histórico do usuário, da avaliação mais recente para a mais antiga."""
    owned = Rating.user_id == user_id
    total = db.scalar(select(func.count()).select_from(Rating).where(owned))
    query = (
        select(Rating)
        .where(owned)
        .options(selectinload(Rating.movie).selectinload(Movie.genres))
        .order_by(Rating.updated_at.desc(), Rating.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    return list(db.scalars(query)), total or 0