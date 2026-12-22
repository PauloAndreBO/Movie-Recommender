import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.preprocessing import normalize


class CollaborativeRecommender:
    """Recomenda filmes que as mesmas pessoas costumam avaliar bem juntos.

    Cada filme vira um vetor com as notas das pessoas (centradas na média de
    cada uma). Filmes com vetores parecidos agradam aos mesmos usuários.
    """

    def __init__(
        self,
        ratings: pd.DataFrame,
        movie_ids: list[int],
        min_item_ratings: int = 5,
    ) -> None:
        """`ratings` precisa das colunas userId, movieId e rating."""
        self.ids = list(movie_ids)
        self.index = {movie_id: i for i, movie_id in enumerate(self.ids)}
        size = len(self.ids)

        data = ratings[ratings["movieId"].isin(self.ids)]
        if data.empty:
            self.matrix = csr_matrix((size, 1))
            self.eligible = np.zeros(size, dtype=bool)
            return

        user_codes, users = pd.factorize(data["userId"])
        centered = data["rating"] - data.groupby("userId")["rating"].transform("mean")
        rows = data["movieId"].map(self.index).to_numpy()
        matrix = csr_matrix(
            (centered.to_numpy(dtype=float), (rows, user_codes)),
            shape=(size, len(users)),
        )
        self.matrix = normalize(matrix)
        # Filmes com poucas avaliações geram semelhanças ao acaso.
        self.eligible = np.bincount(rows, minlength=size) >= min_item_ratings

    def recommend(
        self, weights: dict[int, float], exclude: set[int], limit: int
    ) -> list[tuple[int, float]]:
        """Filmes mais associados aos que o usuário gostou (peso = quanto gostou)."""
        pairs = [(self.index[m], w) for m, w in weights.items() if m in self.index]
        total = sum(abs(w) for _, w in pairs)
        if not pairs or total == 0:
            return []

        rows = [row for row, _ in pairs]
        w = np.array([weight for _, weight in pairs], dtype=float)
        profile = csr_matrix(w) @ self.matrix[rows]
        scores = (self.matrix @ profile.T).toarray().ravel() / total
        scores[~self.eligible] = 0.0

        ranked: list[tuple[int, float]] = []
        for position in np.argsort(-scores, kind="stable"):
            if len(ranked) == limit or scores[position] <= 0:
                break
            movie_id = self.ids[position]
            if movie_id not in exclude:
                ranked.append((movie_id, float(scores[position])))
        return ranked

    def closest(self, movie_id: int, candidates: list[int]) -> int | None:
        """Entre os candidatos, retorna o mais associado ao filme."""
        known = [c for c in candidates if c in self.index]
        if movie_id not in self.index or not known:
            return None
        rows = [self.index[c] for c in known]
        scores = (self.matrix[rows] @ self.matrix[self.index[movie_id]].T)
        scores = scores.toarray().ravel()
        best = int(np.argmax(scores))
        return known[best] if scores[best] > 0 else None