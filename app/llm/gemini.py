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
        timeout: float = 20.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._timeout = timeout
        self._transport = transport

    def generate_json(self, prompt: str, schema: dict[str, Any]) -> str:
        url = f"{BASE_URL}/{self._model}:generateContent"
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseFormat": {
                    "text": {"mimeType": "APPLICATION_JSON", "schema": schema}
                }
            },
        }
        # A chave vai em cabeçalho, nunca na URL, para não aparecer em logs.
        headers = {"x-goog-api-key": self._api_key}

        try:
            with httpx.Client(
                transport=self._transport, timeout=self._timeout
            ) as client:
                response = client.post(url, json=body, headers=headers)
        except httpx.HTTPError as error:
            logger.warning("Falha de rede ao chamar o Gemini: %s", type(error).__name__)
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
        return _extract_text(response)


def _error_message(response: httpx.Response) -> str:
    try:
        return str(response.json()["error"]["message"])[:300]
    except (ValueError, KeyError, TypeError):
        return "sem detalhes"


def _extract_text(response: httpx.Response) -> str:
    try:
        parts = response.json()["candidates"][0]["content"]["parts"]
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise LLMError("Resposta inesperada do provedor de IA.") from error

    text = "".join(
        part["text"]
        for part in parts
        if isinstance(part, dict)
        and isinstance(part.get("text"), str)
        and not part.get("thought")
    )
    if not text.strip():
        raise LLMError("O provedor de IA devolveu uma resposta vazia.")
    return text