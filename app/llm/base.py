from typing import Any, Protocol


class LLMError(Exception):
    """Falha ao obter uma resposta utilizável do modelo de linguagem."""


class LLMClient(Protocol):
    def generate_json(self, prompt: str, schema: dict[str, Any]) -> str:
        """Devolve o texto JSON gerado pelo modelo, seguindo o schema."""