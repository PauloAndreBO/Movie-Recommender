import json

import httpx
import pytest

from app.llm.base import LLMError, LLMUnavailable
from app.llm.gemini import GeminiClient

SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}}
OK_BODY = {"candidates": [{"content": {"parts": [{"text": '{"ok": true}'}]}}]}
OVERLOADED = {"error": {"message": "alta demanda"}}


def make_client(handler, **kwargs) -> GeminiClient:
    kwargs.setdefault("sleep", lambda seconds: None)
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


def test_retries_once_when_model_is_overloaded() -> None:
    calls: list[str] = []
    sleeps: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if len(calls) == 1:
            return httpx.Response(503, json=OVERLOADED)
        return httpx.Response(200, json=OK_BODY)

    text = make_client(handler, sleep=sleeps.append).generate_json("oi", SCHEMA)

    assert text == '{"ok": true}'
    assert len(calls) == 2
    assert len(sleeps) == 1


def test_uses_fallback_model_when_primary_stays_overloaded() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url).split("/models/")[1])
        if "modelo-x" in str(request.url):
            return httpx.Response(503, json=OVERLOADED)
        return httpx.Response(200, json=OK_BODY)

    client = make_client(handler, fallback_model="modelo-reserva")

    assert client.generate_json("oi", SCHEMA) == '{"ok": true}'
    assert calls == [
        "modelo-x:generateContent",
        "modelo-x:generateContent",
        "modelo-reserva:generateContent",
    ]


def test_raises_unavailable_when_every_model_is_overloaded() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return httpx.Response(503, json=OVERLOADED)

    client = make_client(handler, fallback_model="modelo-reserva")

    with pytest.raises(LLMUnavailable):
        client.generate_json("oi", SCHEMA)
    assert len(calls) == 4  # 2 tentativas em cada modelo


def test_timeout_is_not_retried_on_the_same_model() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        raise httpx.ReadTimeout("lento", request=request)

    with pytest.raises(LLMUnavailable):
        make_client(handler).generate_json("oi", SCHEMA)
    assert len(calls) == 1