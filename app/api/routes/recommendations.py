from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models import User
from app.repositories import movie as movie_repository
from app.schemas.recommendation import RecommendationRead
from app.services import recommendation as recommendation_service

router = APIRouter(tags=["Recomendações"])


@router.get("/movies/{movie_id}/similar", response_model=list[RecommendationRead])
def similar_movies(
    movie_id: int,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    if movie_repository.get_movie(db, movie_id) is None:
        raise HTTPException(status_code=404, detail="Filme não encontrado.")
    return recommendation_service.similar_movies(db, movie_id, limit)


@router.get("/users/me/recommendations", response_model=list[RecommendationRead])
def my_recommendations(
    limit: int = Query(10, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return recommendation_service.recommend_for_user(db, user, limit)