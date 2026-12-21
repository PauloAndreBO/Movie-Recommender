from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Genre, User


def get_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def get_genres_by_ids(db: Session, genre_ids: set[int]) -> list[Genre]:
    query = select(Genre).where(Genre.id.in_(genre_ids)).order_by(Genre.name)
    return list(db.scalars(query))