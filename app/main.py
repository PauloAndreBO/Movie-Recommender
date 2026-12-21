from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import auth, health, movies, users
from app.core.config import get_settings
from app.core.database import Base, engine

settings = get_settings()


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

app.include_router(health.router)
app.include_router(movies.router)
app.include_router(auth.router)
app.include_router(users.router)