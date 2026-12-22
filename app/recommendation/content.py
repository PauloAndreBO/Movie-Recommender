import numpy as np
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize


class ContentRecommender:
    """Compara filmes pelas características (gêneros, década e tags)."""

    def __init__(self, documents: dict[int, list[str]]) -> None:
        self.ids = list(documents)
        self.index = {movie_id: i for i, movie_id in enumerate(self.ids)}
        self.with_features = {
            movie_id for movie_id, terms in documents.items() if terms
        }
        # Cada documento já é uma lista de termos.
        self.vectorizer = TfidfVectorizer(analyzer=lambda terms: terms)
        self.matrix = self.vectorizer.fit_transform(documents.values())

    def has_features(self, movie_id: int) -> bool:
        """Informa se o filme tem alguma característica para comparar."""
        return movie_id in self.with_features

    def similar(self, movie_id: int, limit: int) -> list[tuple[int, float]]:
        vector = self.matrix[self.index[movie_id]]
        return self._rank(vector, {movie_id}, limit)

    def recommend(
        self,
        weights: dict[int, float],
        genre_terms: list[str],
        exclude: set[int],
        limit: int,
    ) -> list[tuple[int, float]]:
        """Monta o perfil do usuário e ordena os filmes mais próximos dele."""
        profile = csr_matrix((1, self.matrix.shape[1]))
        if weights:
            rows = self.matrix[[self.index[movie_id] for movie_id in weights]]
            profile = normalize(csr_matrix(list(weights.values())) @ rows)
        if genre_terms:
            # Gêneros favoritos pesam metade do histórico de avaliações.
            profile = profile + 0.5 * self.vectorizer.transform([genre_terms])
        return self._rank(profile, exclude, limit)

    def closest(self, movie_id: int, candidates: list[int]) -> int | None:
        """Entre os candidatos, retorna o mais parecido com o filme."""
        if not candidates:
            return None
        scores = cosine_similarity(
            self.matrix[self.index[movie_id]],
            self.matrix[[self.index[c] for c in candidates]],
        )[0]
        best = int(np.argmax(scores))
        return candidates[best] if scores[best] > 0 else None

    def _rank(
        self, vector: csr_matrix, exclude: set[int], limit: int
    ) -> list[tuple[int, float]]:
        scores = cosine_similarity(vector, self.matrix)[0]
        ranked: list[tuple[int, float]] = []
        for position in np.argsort(-scores, kind="stable"):
            if len(ranked) == limit or scores[position] <= 0:
                break
            movie_id = self.ids[position]
            if movie_id not in exclude:
                ranked.append((movie_id, float(scores[position])))
        return ranked