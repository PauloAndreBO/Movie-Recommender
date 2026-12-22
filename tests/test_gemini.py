import json

import httpx
import pytest

from app.llm.base import LLMError
from app.llm.gemini import GeminiClient

SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}}


def make_client(handler) -> GeminiClient:
    return GeminiClient(
        "chave-secreta", "modelo-x", timeout=5, transport=httpx.MockTransport(handler)
    )


def test_request_format_and_key_in_header() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["key"] = request.headers.get("x-goog-api-key")
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200, json={"candidates": [{"content": {"parts": [{"text": '{"ok": true}'}]}}]}
        )

    text = make_client(handler).generate_json("oi", SCHEMA)

    assert text == '{"ok": true}'
    assert seen["url"].endswith("/models/modelo-x:generateContent")
    assert "chave-secreta" not in seen["url"]
    assert seen["key"] == "chave-secreta"
    assert seen["body"]["contents"][0]["parts"][0]["text"] == "oi"
    assert seen["body"]["generationConfig"]["responseFormat"]["text"]["schema"] == SCHEMA


def test_error_status_raises_without_leaking_key() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={"error": {"message": "modelo inválido"}})

    with pytest.raises(LLMError) as info:
        make_client(handler).generate_json("oi", SCHEMA)

    assert "400" in str(info.value)
    assert "chave-secreta" not in str(info.value)


def test_response_without_candidates_raises() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"candidates": []})

    with pytest.raises(LLMError):
        make_client(handler).generate_json("oi", SCHEMA)