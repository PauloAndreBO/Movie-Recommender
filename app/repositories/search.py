from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Movie


def find_by_title(db: Session, title: str) -> Movie | None:
    """Acha o filme do catálogo que melhor corresponde ao título citado."""
    matches = list(
        db.scalars(
            select(Movie).where(Movie.title.icontains(title, autoescape=True)).limit(20)
        )
    )
    if not matches:
        return None

    wanted = title.casefold()
    exact = [movie for movie in matches if movie.title.casefold() == wanted]
    # Sem título idêntico, o mais curto é o mais próximo do que foi citado.
    return min(exact or matches, key=lambda movie: (len(movie.title), movie.id))