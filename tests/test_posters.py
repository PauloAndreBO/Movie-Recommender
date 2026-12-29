import httpx
from fastapi.testclient import TestClient

from app.api.routes.posters import get_tmdb_id
from app.main import app
from app.services.tmdb import IMAGE_URL, TmdbClient, get_tmdb_client

client = TestClient(app)


def fake_tmdb(status: int, calls: list[str]) -> TmdbClient:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        return httpx.Response(status, json={"poster_path": "/abc.jpg"})

    return TmdbClient("token", httpx.MockTransport(handler))


def get_poster(tmdb: TmdbClient | None) -> httpx.Response:
    app.dependency_overrides[get_tmdb_id] = lambda: 862
    app.dependency_overrides[get_tmdb_client] = lambda: tmdb
    try:
        return client.get("/movies/1/poster", follow_redirects=False)
    finally:
        app.dependency_overrides.pop(get_tmdb_id)
        app.dependency_overrides.pop(get_tmdb_client)


def test_poster_redirects_and_uses_cache() -> None:
    calls: list[str] = []
    tmdb = fake_tmdb(200, calls)
    first = get_poster(tmdb)
    get_poster(tmdb)
    assert first.headers["location"] == f"{IMAGE_URL}/abc.jpg"
    assert calls == ["/3/movie/862"]


def test_poster_without_token() -> None:
    assert get_poster(None).status_code == 503


def test_poster_when_tmdb_fails() -> None:
    assert get_poster(fake_tmdb(500, [])).status_code == 502