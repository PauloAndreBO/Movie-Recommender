import logging
import time

from app.core.config import get_settings
from app.llm.base import LLMError
from app.llm.provider import get_llm_client

SCHEMA = {
    "type": "object",
    "properties": {"ok": {"type": "boolean"}},
    "required": ["ok"],
}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    settings = get_settings()
    client = get_llm_client()
    if client is None:
        raise SystemExit("GEMINI_API_KEY não está configurada no .env.")

    print(
        f"Modelo: {settings.gemini_model} | "
        f"reserva: {settings.gemini_fallback_model or 'nenhum'} | "
        f"raciocínio: {settings.gemini_thinking_level or 'padrão'} | "
        f"limite: {settings.llm_timeout_seconds:g} s"
    )

    start = time.perf_counter()
    try:
        models = client.list_models()
    except LLMError as error:
        raise SystemExit(f"1/2 Falhou ao testar chave e conexão: {error}") from error
    print(
        f"1/2 Chave e conexão ok ({len(models)} modelos listados, "
        f"{time.perf_counter() - start:.1f} s)."
    )
    flash = [name for name in models if "flash" in name]
    print(f"    Modelos flash na lista: {', '.join(flash) or 'nenhum'}")
    if settings.gemini_model not in models:
        print(
            "    Aviso: o modelo configurado não está na primeira página da lista. "
            "Isso não prova que ele não existe."
        )

    start = time.perf_counter()
    try:
        text = client.generate_json("Responda com ok verdadeiro.", SCHEMA)
    except LLMError as error:
        raise SystemExit(
            f"2/2 Falhou na geração após {time.perf_counter() - start:.1f} s: {error}"
        ) from error
    print(f"2/2 Resposta em {time.perf_counter() - start:.1f} s: {text}")


if __name__ == "__main__":
    main()