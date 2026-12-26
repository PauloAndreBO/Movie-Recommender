from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def parse_origins(value: str) -> list[str]:
    """Converte "a, b" em ["a", "b"], sem espaços nem barra no final."""
    origins = (item.strip().rstrip("/") for item in value.split(","))
    return [origin for origin in origins if origin]


def add_cors(app: FastAPI, value: str) -> None:
    """Ativa o CORS só quando há pelo menos uma origem configurada."""
    origins = parse_origins(value)
    if not origins:
        return
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
        expose_headers=["Retry-After"],
    )