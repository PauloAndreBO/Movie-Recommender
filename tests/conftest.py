import os
from collections.abc import Callable, Generator

# Chave exclusiva dos testes, definida antes de importar a aplicação.
os.environ.setdefault("SECRET_KEY", "chave-somente-para-testes-0123456789")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.rate_limit import login_ip_limiter, login_limiter, register_limiter
from app.main import app
from app.services.recommendation import clear_cache


@pytest.fixture(autouse=True)
def reset_global_state() -> None:
    """Cada teste começa sem modelo em cache e sem limites acumulados."""
    clear_cache()
    login_limiter.clear()
    login_ip_limiter.clear()
    register_limiter.clear()


@pytest.fixture
def db() -> Generator[Session, None, None]:
    """Banco em memória, novo a cada teste."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def login(client: TestClient) -> Callable[[str], dict[str, str]]:
    """Cadastra um usuário e devolve o cabeçalho de autenticação."""

    def _login(email: str = "ana@example.com") -> dict[str, str]:
        password = "senha-segura-123"
        client.post(
            "/auth/register",
            json={"name": "Ana", "email": email, "password": password},
        )
        response = client.post(
            "/auth/login", data={"username": email, "password": password}
        )
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _login