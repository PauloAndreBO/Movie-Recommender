import json

import httpx
import pytest

from app.llm.base import LLMError
from app.llm.gemini import GeminiClient

SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}}
OK_BODY = {"candidates": [{"content": {"parts": [{"text": '{"ok": true}'}]}}]}


def make_client(handler, **kwargs) -> GeminiClient:
    return GeminiClient(
        "chave-secreta",
        "modelo-x",
        timeout=5,
        transport=httpx.MockTransport(handler),
        **kwargs,
    )


def test_request_format_and_key_in_header() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["key"] = request.headers.get("x-goog-api-key")
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=OK_BODY)

    text = make_client(handler).generate_json("oi", SCHEMA)

    assert text == '{"ok": true}'
    assert seen["url"].endswith("/models/modelo-x:generateContent")
    assert "chave-secreta" not in seen["url"]
    assert seen["key"] == "chave-secreta"
    assert seen["body"]["contents"][0]["parts"][0]["text"] == "oi"
    assert seen["body"]["generationConfig"]["responseFormat"]["text"]["schema"] == SCHEMA


def test_thinking_level_is_sent_when_configured() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["config"] = json.loads(request.content)["generationConfig"]
        return httpx.Response(200, json=OK_BODY)

    make_client(handler, thinking_level="low").generate_json("oi", SCHEMA)

    assert seen["config"]["thinkingConfig"] == {"thinkingLevel": "low"}


def test_thinking_level_is_omitted_by_default() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["config"] = json.loads(request.content)["generationConfig"]
        return httpx.Response(200, json=OK_BODY)

    make_client(handler).generate_json("oi", SCHEMA)

    assert "thinkingConfig" not in seen["config"]


def test_list_models() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["method"] = request.method
        seen["key"] = request.headers.get("x-goog-api-key")
        return httpx.Response(
            200, json={"models": [{"name": "models/modelo-x"}, {"name": "models/outro"}]}
        )

    names = make_client(handler).list_models()

    assert names == ["modelo-x", "outro"]
    assert seen == {"method": "GET", "key": "chave-secreta"}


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