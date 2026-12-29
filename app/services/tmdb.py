from functools import lru_cache

import httpx

from app.core.config import get_settings

API_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w342"


class TmdbClient:
    """Busca o endereço dos pôsteres no TMDB, com cache em memória."""

    def __init__(self, token: str, transport: httpx.BaseTransport | None = None) -> None:
        self._http = httpx.Client(
            base_url=API_URL,
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
            transport=transport,
        )
        self._cache: dict[int, str | None] = {}

    def poster_url(self, tmdb_id: int) -> str | None:
        if tmdb_id in self._cache:
            return self._cache[tmdb_id]

        response = self._http.get(f"/movie/{tmdb_id}")
        path = None
        if response.status_code != 404:
            response.raise_for_status()
            path = response.json().get("poster_path")

        url = f"{IMAGE_URL}{path}" if path else None
        self._cache[tmdb_id] = url
        return url


@lru_cache
def get_tmdb_client() -> TmdbClient | None:
    token = get_settings().tmdb_api_token
    return TmdbClient(token.get_secret_value()) if token else None