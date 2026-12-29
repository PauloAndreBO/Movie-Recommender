from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, health, movies, posters, recommendations, users
from app.core.config import get_settings
from app.core.cors import add_cors
from app.core.database import Base, engine

settings = get_settings()
STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Cria as tabelas que ainda não existem.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API REST de recomendação personalizada de filmes.",
    lifespan=lifespan,
)

add_cors(app, settings.cors_origins)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


for module in (health, movies, posters, auth, users, recommendations):
    app.include_router(module.router)

# Interface web: arquivos estáticos servidos pela própria API.
app.mount("/app", StaticFiles(directory=STATIC_DIR, html=True), name="interface")