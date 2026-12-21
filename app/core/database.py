from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

# O SQLite exige esta opção para funcionar com as threads do FastAPI.
connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Classe base dos modelos do banco."""


def get_db() -> Generator[Session, None, None]:
    """Fornece uma sessão por requisição e a fecha ao final."""
    with SessionLocal() as session:
        yield session