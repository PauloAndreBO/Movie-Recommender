from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models import Rating, User
from app.repositories import movie as movie_repository
from app.repositories import rating as rating_repository
from app.repositories import user as user_repository
from app.schemas.movie import GenreRead
from app.schemas.rating import RatingPage, RatingRead, RatingWrite
from app.schemas.user import FavoriteGenresUpdate, UserRead, UserUpdate

router = APIRouter(prefix="/users/me", tags=["Meu perfil"])


@router.get("", response_model=UserRead)
def read_profile(user: User = Depends(get_current_user)):
    return user


@router.patch("", response_model=UserRead)
def update_profile(
    data: UserUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user.name = data.name
    db.commit()
    return user


@router.delete("", status_code=204)
def delete_account(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    db.delete(user)
    db.commit()
    return Response(status_code=204)


@router.get("/genres", response_model=list[GenreRead])
def read_favorite_genres(user: User = Depends(get_current_user)):
    return user.favorite_genres


@router.put("/genres", response_model=list[GenreRead])
def replace_favorite_genres(
    data: FavoriteGenresUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    genre_ids = set(data.genre_ids)
    genres = user_repository.get_genres_by_ids(db, genre_ids)
    if len(genres) != len(genre_ids):
        raise HTTPException(status_code=404, detail="Gênero não encontrado.")
    user.favorite_genres = genres
    db.commit()
    return genres


@router.get("/ratings", response_model=RatingPage)
def read_ratings(
    page: int = Query(1, ge=1, le=10_000),
    size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = rating_repository.list_ratings(db, user.id, page, size)
    return {"items": items, "total": total, "page": page, "size": size}


@router.put("/ratings/{movie_id}", response_model=RatingRead)
def rate_movie(
    movie_id: int,
    data: RatingWrite,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    movie = movie_repository.get_movie(db, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Filme não encontrado.")

    rating = rating_repository.get_rating(db, user.id, movie_id)
    if rating is None:
        rating = Rating(user_id=user.id, movie=movie, score=data.score)
        db.add(rating)
    else:
        rating.score = data.score
    db.commit()
    return rating


@router.delete("/ratings/{movie_id}", status_code=204)
def delete_rating(
    movie_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rating = rating_repository.get_rating(db, user.id, movie_id)
    if rating is None:
        raise HTTPException(status_code=404, detail="Avaliação não encontrada.")
    db.delete(rating)
    db.commit()
    return Response(status_code=204)