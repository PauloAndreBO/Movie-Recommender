from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import User
from app.repositories import user as user_repository
from app.schemas.user import UserCreate

# Usado quando o e-mail não existe, para o login levar um tempo parecido.
DUMMY_HASH = hash_password("senha-inexistente")


class EmailAlreadyRegistered(Exception):
    pass


def register_user(db: Session, data: UserCreate) -> User:
    email = data.email.lower()
    if user_repository.get_by_email(db, email):
        raise EmailAlreadyRegistered

    user = User(
        name=data.name, email=email, password_hash=hash_password(data.password)
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:  # dois cadastros simultâneos
        db.rollback()
        raise EmailAlreadyRegistered from error
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = user_repository.get_by_email(db, email.lower())
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    return user if verify_password(password, user.password_hash) else None