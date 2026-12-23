from typing import Any, Protocol


class LLMError(Exception):
    """Falha ao obter uma resposta utilizável do modelo de linguagem."""


class LLMUnavailable(LLMError):
    """Falha temporária (sobrecarga ou tempo esgotado): tentar de novo pode resolver."""

    def __init__(self, message: str, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable  # vale repetir no mesmo modelo?


class LLMClient(Protocol):
    def generate_json(self, prompt: str, schema: dict[str, Any]) -> str:
        """Devolve o texto JSON gerado pelo modelo, seguindo o schema."""