from dataclasses import dataclass

import pandas as pd

from app.recommendation.collaborative import CollaborativeRecommender
from app.recommendation.content import ContentRecommender
from app.recommendation.hybrid import CANDIDATES, HYBRID_ALPHA, blend
from app.services.recommendation import LIKED_SCORE

METHODS = ("conteudo", "colaborativo", "hibrido", "popularidade")


@dataclass(frozen=True)
class Metrics:
    users: int  # usuários avaliados
    precision: float  # parcela das recomendações que o usuário gostou
    recall: float  # parcela dos filmes que ele gostou que foram recomendados
    hit_rate: float  # usuários com pelo menos um acerto
    coverage: float  # parcela do catálogo que chegou a ser recomendada


def _metrics(
    entries: list[tuple[int, int, list[int]]], catalog_size: int, k: int
) -> Metrics:
    if not entries:
        return Metrics(0, 0.0, 0.0, 0.0, 0.0)

    count = len(entries)
    recommended = set().union(*(set(items) for _, _, items in entries))
    return Metrics(
        users=count,
        precision=sum(hits / k for hits, _, _ in entries) / count,
        recall=sum(hits / total for hits, total, _ in entries) / count,
        hit_rate=sum(1 for hits, _, _ in entries if hits) / count,
        coverage=len(recommended) / catalog_size,
    )


def evaluate(
    recommender: ContentRecommender,
    ratings: pd.DataFrame,
    k: int = 10,
    min_ratings: int = 20,
    train_fraction: float = 0.8,
    relevant_score: float = 4.0,
    alpha: float = HYBRID_ALPHA,
) -> dict[str, Metrics]:
    """Avaliação offline com divisão temporal por usuário.

    As avaliações mais antigas de cada usuário (train_fraction) formam o perfil.
    As mais recentes são o gabarito: o filme é relevante se a nota for alta.
    Compara conteúdo, colaborativo e híbrido com um baseline de popularidade.
    O modelo colaborativo é treinado só com as avaliações de treino.
    """
    ratings = ratings[ratings["movieId"].isin(list(recommender.index))]
    sizes = ratings.groupby("userId")["movieId"].transform("size")
    ratings = ratings[sizes >= min_ratings].sort_values(
        ["userId", "timestamp", "movieId"]
    )

    train_parts, test_parts = [], []
    for _, group in ratings.groupby("userId"):
        cut = int(len(group) * train_fraction)
        train_parts.append(group.iloc[:cut])
        test_parts.append(group.iloc[cut:])

    if not train_parts:
        return {name: Metrics(0, 0.0, 0.0, 0.0, 0.0) for name in METHODS}

    train = pd.concat(train_parts)
    test = pd.concat(test_parts)
    collaborative = CollaborativeRecommender(train, recommender.ids)
    popularity = [int(movie_id) for movie_id in train["movieId"].value_counts().index]
    test_by_user = {user: group for user, group in test.groupby("userId")}

    entries: dict[str, list[tuple[int, int, list[int]]]] = {n: [] for n in METHODS}
    for user, train_user in train.groupby("userId"):
        test_user = test_by_user.get(user)
        if test_user is None:
            continue

        relevant = {
            int(movie_id)
            for movie_id in test_user.loc[test_user["rating"] >= relevant_score, "movieId"]
        }
        liked = train_user[train_user["rating"] >= LIKED_SCORE]
        if not relevant or liked.empty:
            continue

        seen = {int(movie_id) for movie_id in train_user["movieId"]}
        weights = {
            int(movie_id): float(score) - 3
            for movie_id, score in zip(liked["movieId"], liked["rating"], strict=True)
        }
        content = recommender.recommend(weights, [], seen, CANDIDATES)
        collaborative_ranked = collaborative.recommend(weights, seen, CANDIDATES)

        lists = {
            "conteudo": [m for m, _ in content[:k]],
            "colaborativo": [m for m, _ in collaborative_ranked[:k]],
            "hibrido": [
                item.movie_id
                for item in blend(content, collaborative_ranked, alpha, k)
            ],
            "popularidade": [m for m in popularity if m not in seen][:k],
        }
        for name, recommended in lists.items():
            hits = len(relevant & set(recommended))
            entries[name].append((hits, len(relevant), recommended))

    catalog_size = len(recommender.ids)
    return {name: _metrics(entries[name], catalog_size, k) for name in METHODS}