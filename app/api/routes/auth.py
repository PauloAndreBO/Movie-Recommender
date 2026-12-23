from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import login_ip_limiter, login_limiter, register_limiter
from app.core.security import create_access_token
from app.schemas.user import Token, UserCreate, UserRead
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "desconhecido"


def _too_many_requests(wait: int, detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=detail,
        headers={"Retry-After": str(wait)},
    )


@router.post("/register", response_model=UserRead, status_code=201)
def register(request: Request, data: UserCreate, db: Session = Depends(get_db)):
    client_ip = _client_ip(request)
    wait = register_limiter.retry_after(client_ip)
    if wait:
        raise _too_many_requests(
            wait, "Muitos cadastros a partir deste endereço. Tente novamente mais tarde."
        )
    register_limiter.register_attempt(client_ip)

    try:
        return auth_service.register_user(db, data)
    except auth_service.EmailAlreadyRegistered as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="E-mail já cadastrado.",
        ) from error


@router.post("/login", response_model=Token)
def login(
    request: Request,
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    # Dois limites: por IP e e-mail (protege a conta) e só por IP (impede
    # testar muitos e-mails diferentes a partir do mesmo endereço).
    client_ip = _client_ip(request)
    key = (client_ip, form.username.lower())

    wait = max(login_limiter.retry_after(key), login_ip_limiter.retry_after(client_ip))
    if wait:
        raise _too_many_requests(
            wait, "Muitas tentativas de login. Tente novamente mais tarde."
        )

    # O padrão OAuth2 chama o campo de "username"; aqui ele é o e-mail.
    user = auth_service.authenticate(db, form.username, form.password)
    if user is None:
        login_limiter.register_failure(key)
        login_ip_limiter.register_failure(client_ip)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    login_limiter.reset(key)
    return Token(access_token=create_access_token(user.id))