from fastapi.testclient import TestClient

from app.core.rate_limit import AttemptLimiter, login_limiter

USER = {"name": "Ana", "email": "ana@example.com", "password": "senha-segura-123"}
WRONG = {"username": USER["email"], "password": "errada-123"}


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_limiter_blocks_and_releases_after_window() -> None:
    clock = FakeClock()
    limiter = AttemptLimiter(max_attempts=3, window_seconds=60, clock=clock)
    key = ("127.0.0.1", "ana@example.com")

    for _ in range(3):
        assert limiter.retry_after(key) == 0
        limiter.register_failure(key)

    assert limiter.retry_after(key) == 60
    clock.now = 59
    assert limiter.retry_after(key) == 1
    clock.now = 60
    assert limiter.retry_after(key) == 0


def test_limiter_reset() -> None:
    limiter = AttemptLimiter(max_attempts=1, window_seconds=60)
    limiter.register_failure("chave")
    assert limiter.retry_after("chave") > 0

    limiter.reset("chave")

    assert limiter.retry_after("chave") == 0


def test_login_is_blocked_after_repeated_failures(client: TestClient) -> None:
    client.post("/auth/register", json=USER)

    for _ in range(login_limiter.max_attempts):
        assert client.post("/auth/login", data=WRONG).status_code == 401

    blocked = client.post(
        "/auth/login",
        data={"username": USER["email"], "password": USER["password"]},
    )
    other = client.post(
        "/auth/login",
        data={"username": "outra@example.com", "password": "errada-123"},
    )

    assert blocked.status_code == 429
    assert int(blocked.headers["Retry-After"]) > 0
    assert other.status_code == 401


def test_successful_login_resets_counter(client: TestClient) -> None:
    client.post("/auth/register", json=USER)
    correct = {"username": USER["email"], "password": USER["password"]}

    for _ in range(login_limiter.max_attempts - 1):
        client.post("/auth/login", data=WRONG)
    assert client.post("/auth/login", data=correct).status_code == 200

    for _ in range(login_limiter.max_attempts - 1):
        assert client.post("/auth/login", data=WRONG).status_code == 401