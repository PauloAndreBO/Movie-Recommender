from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.cors import add_cors, parse_origins

ORIGIN = "http://localhost:3000"


def make_client(origins: str) -> TestClient:
    app = FastAPI()
    add_cors(app, origins)

    @app.get("/ping")
    def ping() -> dict[str, bool]:
        return {"ok": True}

    return TestClient(app)


def test_parse_origins_ignores_spaces_slashes_and_empty_items() -> None:
    value = " http://a.com/ , ,http://b.com"
    assert parse_origins(value) == ["http://a.com", "http://b.com"]


def test_allowed_origin_receives_cors_header() -> None:
    response = make_client(ORIGIN).get("/ping", headers={"Origin": ORIGIN})
    assert response.headers["access-control-allow-origin"] == ORIGIN


def test_unknown_origin_receives_no_cors_header() -> None:
    client = make_client(ORIGIN)
    response = client.get("/ping", headers={"Origin": "http://outro.com"})
    assert "access-control-allow-origin" not in response.headers


def test_cors_is_disabled_by_default() -> None:
    response = make_client("").get("/ping", headers={"Origin": ORIGIN})
    assert "access-control-allow-origin" not in response.headers