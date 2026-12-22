from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.llm.base import LLMClient, LLMError
from app.llm.provider import get_llm_client
from app.models import User
from app.repositories import movie as movie_repository
from app.schemas.recommendation import RecommendationRead
from app.schemas.search import NaturalSearchRequest, NaturalSearchResult
from app.services import ai as ai_service
from app.services import recommendation as recommendation_service

router = APIRouter(tags=["Recomendações"])


def _require_llm(llm: LLMClient | None) -> LLMClient:
    if llm is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recurso de IA não configurado.",
        )
    return llm


def _consume_quota(user: User) -> None:
    try:
        ai_service.consume_quota(user.id)
    except ai_service.QuotaExceeded as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Muitas chamadas de IA. Tente novamente em instantes.",
            headers={"Retry-After": str(error.retry_after)},
        ) from error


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
    explain: bool = Query(
        False, description="Reescreve os motivos com IA (limite de 10 filmes)."
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    llm: LLMClient | None = Depends(get_llm_client),
):
    if explain:
        if limit > ai_service.MAX_EXPLAINED:
            raise HTTPException(
                status_code=422,
                detail=f"Com explicação por IA, o limite máximo é {ai_service.MAX_EXPLAINED}.",
            )
        llm = _require_llm(llm)
        _consume_quota(user)

    results = recommendation_service.recommend_for_user(db, user, limit)
    if explain and results:
        results = ai_service.explain_recommendations(db, user, results, llm)
    return results


@router.post("/recommendations/search", response_model=NaturalSearchResult)
def natural_search(
    data: NaturalSearchRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    llm: LLMClient | None = Depends(get_llm_client),
):
    llm = _require_llm(llm)
    _consume_quota(user)
    try:
        return ai_service.natural_search(db, user, data.query, data.limit, llm)
    except ai_service.QueryNotUnderstood as error:
        raise HTTPException(
            status_code=422,
            detail="Não consegui entender o pedido. Cite gêneros, uma época ou filmes de referência.",
        ) from error
    except LLMError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="O serviço de IA não respondeu corretamente. Tente novamente.",
        ) from error