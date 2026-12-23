import logging

from app.llm.base import LLMError
from app.llm.provider import get_llm_client

SCHEMA = {
    "type": "object",
    "properties": {"ok": {"type": "boolean"}},
    "required": ["ok"],
}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    client = get_llm_client()
    if client is None:
        raise SystemExit("GEMINI_API_KEY não está configurada no .env.")

    try:
        text = client.generate_json("Responda com ok verdadeiro.", SCHEMA)
    except LLMError as error:
        raise SystemExit(f"Falhou: {error}")

    print("Resposta do modelo:", text)


if __name__ == "__main__":
    main()