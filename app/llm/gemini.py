import logging
import time
from collections.abc import Callable
from typing import Any

import httpx

from app.llm.base import LLMError, LLMUnavailable

logger = logging.getLogger(__name__)

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
MAX_ATTEMPTS = 2  # por modelo, só para erro 503
RETRY_DELAY = 2.0  # segundos


class GeminiClient:
    """Cliente mínimo da API REST do Gemini (generateContent)."""

    def __init__(
        self,
        api_key: str,
        model: str,
        timeout: float = 45.0,
        thinking_level: str | None = None,
        fallback_model: str | None = None,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout
        self._thinking_level = thinking_level
        self._fallback_model = fallback_model
        self._transport = transport
        self._sleep = sleep

    def generate_json(self, prompt: str, schema: dict[str, Any]) -> str:
        generation_config: dict[str, Any] = {
            "responseFormat": {
                "text": {"mimeType": "APPLICATION_JSON", "schema": schema}
            }
        }
        if self._thinking_level:
            generation_config["thinkingConfig"] = {
                "thinkingLevel": self._thinking_level
            }
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": generation_config,
        }

        models = [self._model]
        if self._fallback_model and self._fallback_model != self._model:
            models.append(self._fallback_model)

        last_error: LLMUnavailable | None = None
        for model in models:
            try:
                return self._generate(model, body)
            except LLMUnavailable as error:
                logger.warning("Modelo %s indisponível: %s", model, error)
                last_error = error
        assert last_error is not None
        raise last_error

    def list_models(self) -> list[str]:
        """Nomes dos modelos da primeira página; serve para testar chave e rede."""
        response = self._send("GET", BASE_URL)
        try:
            return [
                str(model["name"]).removeprefix("models/")
                for model in response.json()["models"]
            ]
        except (ValueError, KeyError, TypeError) as error:
            raise LLMError("Resposta inesperada do provedor de IA.") from error

    def _generate(self, model: str, body: dict[str, Any]) -> str:
        url = f"{BASE_URL}/{model}:generateContent"
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                return _extract_text(self._send("POST", url, json=body))
            except LLMUnavailable as error:
                if not error.retryable or attempt == MAX_ATTEMPTS:
                    raise
                self._sleep(RETRY_DELAY)
        raise AssertionError("inalcançável")

    def _send(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        # A chave vai em cabeçalho, nunca na URL, para não aparecer em logs.
        headers = {"x-goog-api-key": self._api_key}
        try:
            with httpx.Client(
                transport=self._transport, timeout=self._timeout
            ) as client:
                response = client.request(method, url, headers=headers, **kwargs)
        except httpx.TimeoutException as error:
            logger.warning("Gemini não respondeu em %g s.", self._timeout)
            raise LLMUnavailable(
                "O provedor de IA demorou demais para responder."
            ) from error
        except httpx.HTTPError as error:
            logger.warning("Falha de rede ao chamar o Gemini: %s", type(error).__name__)
            raise LLMError("Falha de comunicação com o provedor de IA.") from error

        if response.status_code in (503, 504):
            logger.warning(
                "Gemini respondeu %s: %s",
                response.status_code,
                _error_message(response),
            )
            raise LLMUnavailable(
                f"O provedor de IA está indisponível no momento (erro {response.status_code}).",
                retryable=response.status_code == 503,
            )
        if response.status_code != 200:
            logger.warning(
                "Gemini respondeu %s: %s",
                response.status_code,
                _error_message(response),
            )
            raise LLMError(
                f"O provedor de IA respondeu com erro {response.status_code}."
            )
        return response


def _error_message(response: httpx.Response) -> str:
    try:
        return str(response.json()["error"]["message"])[:300]
    except (ValueError, KeyError, TypeError):
        return "sem detalhes"


def _extract_text(response: httpx.Response) -> str:
    try:
        parts = response.json()["candidates"][0]["content"]["parts"]
    except (ValueError, KeyError, IndexError, TypeError) as error:
        logger.warning(
            "Gemini respondeu 200, mas sem texto utilizável: %s", response.text[:300]
        )
        raise LLMError("Resposta inesperada do provedor de IA.") from error

    text = "".join(
        part["text"]
        for part in parts
        if isinstance(part, dict)
        and isinstance(part.get("text"), str)
        and not part.get("thought")
    )
    if not text.strip():
        logger.warning("Gemini respondeu 200, mas com texto vazio.")
        raise LLMError("O provedor de IA devolveu uma resposta vazia.")
    return text