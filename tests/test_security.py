from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.security import ALGORITHM, create_access_token

NOW = datetime.now(timezone.utc)
SECRET = get_settings().secret_key.get_secret_value()
OTHER_SECRET = "outra-chave-completamente-diferente-123456"

INVALID_TOKENS = {
    "expirado": ({"sub": "1", "exp": NOW - timedelta(minutes=1)}, SECRET),
    "sem_expiracao": ({"sub": "1"}, SECRET),
    "sub_invalido": ({"sub": "abc", "exp": NOW + timedelta(hours=1)}, SECRET),
    "usuario_inexistente": ({"sub": "9999", "exp": NOW + timedelta(hours=1)}, SECRET),
    "assinatura_falsa": ({"sub": "1", "exp": NOW + timedelta(hours=1)}, OTHER_SECRET),
}


def test_valid_token_is_accepted(client: TestClient, login) -> None:
    login()
    token = create_access_token(1)

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200


@pytest.mark.parametrize(
    "claims, secret", list(INVALID_TOKENS.values()), ids=list(INVALID_TOKENS)
)
def test_invalid_tokens_are_rejected(
    client: TestClient, login, claims: dict, secret: str
) -> None:
    login()  # garante que o usuário 1 existe
    token = jwt.encode(claims, secret, algorithm=ALGORITHM)

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401