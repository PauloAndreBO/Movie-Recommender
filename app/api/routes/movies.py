from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories import movie as movie_repository
from app.schemas.movie import GenreRead, MoviePage, MovieRead

router = APIRouter(tags=["Catálogo"])


@router.get("/movies", response_model=MoviePage)
def list_movies(
    search: str | None = Query(None, max_length=100),
    genre: str | None = Query(None, max_length=50),
    year: int | None = Query(None, ge=1870, le=2100),
    page: int = Query(1, ge=1, le=10_000),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = movie_repository.list_movies(db, search, genre, year, page, size)
    return {"items": items, "total": total, "page": page, "size": size}


@router.get("/movies/{movie_id}", response_model=MovieRead)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = movie_repository.get_movie(db, movie_id)
    if movie is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Filme não encontrado.",
        )
    return movie


@router.get("/genres", response_model=list[GenreRead])
def list_genres(db: Session = Depends(get_db)):
    return movie_repository.list_genres(db)