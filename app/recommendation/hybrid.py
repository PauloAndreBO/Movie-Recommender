from dataclasses import dataclass

# Peso do conteúdo na mistura (o restante é do colaborativo).
# Escolhido com scripts/tune_alpha.py: acima de 0.3 a precisão cai bastante.
HYBRID_ALPHA = 0.2
# Quantos candidatos cada método entrega antes da mistura.
CANDIDATES = 200


@dataclass(frozen=True)
class Blended:
    movie_id: int
    score: float  # 0 a 1, relativo ao melhor candidato
    content: float  # parte da nota vinda do conteúdo
    collaborative: float  # parte da nota vinda do colaborativo


def _scale(items: list[tuple[int, float]]) -> dict[int, float]:
    """Escala as notas para que a melhor valha 1."""
    top = max((score for _, score in items), default=0.0)
    if top <= 0:
        return {}
    return {movie_id: score / top for movie_id, score in items}


def blend(
    content: list[tuple[int, float]],
    collaborative: list[tuple[int, float]],
    alpha: float,
    limit: int,
) -> list[Blended]:
    """Mistura os dois rankings. Se um método não tem resposta, o outro decide."""
    if not collaborative:
        alpha = 1.0
    elif not content:
        alpha = 0.0

    scaled_content = _scale(content)
    scaled_collaborative = _scale(collaborative)

    results = []
    for movie_id in scaled_content.keys() | scaled_collaborative.keys():
        from_content = alpha * scaled_content.get(movie_id, 0.0)
        from_collaborative = (1 - alpha) * scaled_collaborative.get(movie_id, 0.0)
        results.append(
            Blended(
                movie_id,
                from_content + from_collaborative,
                from_content,
                from_collaborative,
            )
        )

    results.sort(key=lambda item: (-item.score, item.movie_id))
    return results[:limit]