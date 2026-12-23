import logging
from typing import Any

import httpx

from app.llm.base import LLMError

logger = logging.getLogger(__name__)

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiClient:
    """Cliente mínimo da API REST do Gemini (generateContent)."""

    def __init__(
        self,
        api_key: str,
        model: str,
        timeout: float = 45.0,
        thinking_level: str | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout
        self._thinking_level = thinking_level
        self._transport = transport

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

        response = self._send(
            "POST",
            f"{BASE_URL}/{self._model}:generateContent",
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": generation_config,
            },
        )
        return _extract_text(response)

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

    def _send(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        # A chave vai em cabeçalho, nunca na URL, para não aparecer em logs.
        headers = {"x-goog-api-key": self._api_key}
        try:
            with httpx.Client(
                transport=self._transport, timeout=self._timeout
            ) as client:
                response = client.request(method, url, headers=headers, **kwargs)
        except httpx.HTTPError as error:
            logger.warning(
                "Falha de rede ao chamar o Gemini (%s, limite de %g s).",
                type(error).__name__,
                self._timeout,
            )
            raise LLMError("Falha de comunicação com o provedor de IA.") from error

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