import re
from collections import Counter


def prioritize(
    ranked: list[tuple[int, float]],
    tag_rows: list[tuple[int, str]],
    query: str,
    excluded: set[int],
) -> tuple[list[tuple[int, float]], dict[int, list[str]]]:
    """Põe na frente os filmes com as tags pedidas.

    Vale primeiro a tag que o usuário digitou e, depois, as tags mais raras.
    """
    rows = set(tag_rows)
    counts = Counter(tag for _, tag in rows)
    typed = query.casefold()

    matched: dict[int, list[str]] = {}
    for movie_id, tag in sorted(rows):
        if movie_id not in excluded:
            matched.setdefault(movie_id, []).append(tag)

    def key(item: tuple[int, float]) -> tuple[int, float]:
        tags = matched.get(item[0], [])
        literal = sum(bool(re.search(rf"\b{re.escape(tag)}\b", typed)) for tag in tags)
        return (-literal, -sum(1 / counts[tag] for tag in tags))

    known = {movie_id for movie_id, _ in ranked}
    extra = [(movie_id, 0.0) for movie_id in matched if movie_id not in known]
    return sorted(ranked + extra, key=key), matched