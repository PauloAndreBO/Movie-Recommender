from app.core.config import get_settings
from app.llm.base import LLMClient
from app.llm.gemini import GeminiClient


def get_llm_client() -> LLMClient | None:
    """Cliente de IA configurado, ou None se não houver chave."""
    settings = get_settings()
    key = (
        settings.gemini_api_key.get_secret_value().strip()
        if settings.gemini_api_key
        else ""
    )
    if not key:
        return None
    return GeminiClient(
        api_key=key,
        model=settings.gemini_model,
        timeout=settings.llm_timeout_seconds,
        thinking_level=settings.gemini_thinking_level.strip() or None,
        fallback_model=settings.gemini_fallback_model.strip() or None,
    )