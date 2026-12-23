import math
import time
from collections import deque
from collections.abc import Callable, Hashable
from threading import Lock


class AttemptLimiter:
    """Limita tentativas por chave dentro de uma janela de tempo.

    Fica na memória do processo: é zerado ao reiniciar o servidor.
    """

    def __init__(
        self,
        max_attempts: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
        max_keys: int = 10_000,
    ) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._clock = clock
        self._max_keys = max_keys
        self._failures: dict[Hashable, deque[float]] = {}
        self._lock = Lock()

    def _active(self, key: Hashable, now: float) -> deque[float] | None:
        """Tentativas ainda dentro da janela (chamar com o lock já obtido)."""
        attempts = self._failures.get(key)
        if attempts is None:
            return None
        while attempts and now - attempts[0] >= self.window_seconds:
            attempts.popleft()
        if not attempts:
            del self._failures[key]
            return None
        return attempts

    def retry_after(self, key: Hashable) -> int:
        """Segundos até poder tentar de novo; 0 se a chave está liberada."""
        with self._lock:
            now = self._clock()
            attempts = self._active(key, now)
            if attempts is None or len(attempts) < self.max_attempts:
                return 0
            return max(1, math.ceil(self.window_seconds - (now - attempts[0])))

    def register_failure(self, key: Hashable) -> None:
        with self._lock:
            now = self._clock()
            attempts = self._active(key, now)
            if attempts is None:
                if len(self._failures) >= self._max_keys:
                    for other in list(self._failures):
                        self._active(other, now)
                if len(self._failures) >= self._max_keys:
                    # Ainda cheio: descarta a chave mais antiga.
                    self._failures.pop(next(iter(self._failures)))
                attempts = self._failures.setdefault(
                    key, deque(maxlen=self.max_attempts)
                )
            attempts.append(now)

    # Para usos em que toda chamada conta, não só as que falham.
    register_attempt = register_failure

    def reset(self, key: Hashable) -> None:
        with self._lock:
            self._failures.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._failures.clear()


# 5 erros de senha por e-mail e IP a cada 15 minutos.
login_limiter = AttemptLimiter(max_attempts=5, window_seconds=15 * 60)
# 20 erros de login por IP a cada 15 minutos, qualquer que seja o e-mail.
login_ip_limiter = AttemptLimiter(max_attempts=20, window_seconds=15 * 60)
# 10 cadastros por IP por hora.
register_limiter = AttemptLimiter(max_attempts=10, window_seconds=60 * 60)