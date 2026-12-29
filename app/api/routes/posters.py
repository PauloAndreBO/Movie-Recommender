import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import engine
from app.models import Movie
from app.services.tmdb import TmdbClient, get_tmdb_client

router = APIRouter(tags=["posters"])


def get_tmdb_id(movie_id: int) -> int | None:
    with Session(engine) as db:
        movie = db.get(Movie, movie_id)
        if movie is None:
            raise HTTPException(404, "Filme não encontrado.")
        return movie.tmdb_id


@router.get("/movies/{movie_id}/poster", response_class=RedirectResponse)
def poster(
    tmdb_id: int | None = Depends(get_tmdb_id),
    client: TmdbClient | None = Depends(get_tmdb_client),
) -> RedirectResponse:
    if client is None:
        raise HTTPException(503, "Pôsteres não configurados.")
    try:
        url = client.poster_url(tmdb_id) if tmdb_id else None
    except httpx.HTTPError as error:
        raise HTTPException(502, "Falha ao consultar o TMDB.") from error
    if url is None:
        raise HTTPException(404, "Pôster não disponível.")
    return RedirectResponse(url)