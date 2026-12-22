import pandas as pd
import pytest

from app.recommendation.content import ContentRecommender
from app.recommendation.evaluation import evaluate

DOCUMENTS = {
    1: ["genero:a", "decada:1990"],
    2: ["genero:a", "decada:1990"],
    3: ["genero:b"],
    4: ["genero:b"],
    5: ["genero:a"],
}


@pytest.fixture
def ratings() -> pd.DataFrame:
    # Nos 4 primeiros filmes (treino), o usuário gosta de 1 e 5.
    # No último (teste), dá nota alta ao filme 2, parecido com os que gostou.
    return pd.DataFrame(
        {
            "userId": [1] * 5,
            "movieId": [1, 3, 4, 5, 2],
            "rating": [5.0, 2.0, 2.0, 4.0, 5.0],
            "timestamp": [1, 2, 3, 4, 5],
        }
    )


def test_content_beats_popularity_on_simple_case(ratings: pd.DataFrame) -> None:
    results = evaluate(
        ContentRecommender(DOCUMENTS), ratings, k=1, min_ratings=5
    )

    assert results["conteudo"].users == 1
    assert results["conteudo"].precision == pytest.approx(1.0)
    assert results["conteudo"].recall == pytest.approx(1.0)
    assert results["conteudo"].hit_rate == pytest.approx(1.0)
    assert results["popularidade"].precision == pytest.approx(0.0)


def test_hybrid_is_reported_and_falls_back_to_content(
    ratings: pd.DataFrame,
) -> None:
    results = evaluate(
        ContentRecommender(DOCUMENTS), ratings, k=1, min_ratings=5
    )

    assert set(results) == {"conteudo", "colaborativo", "hibrido", "popularidade"}
    # Sem dados suficientes, o colaborativo não recomenda e o híbrido vira conteúdo.
    assert results["colaborativo"].precision == pytest.approx(0.0)
    assert results["hibrido"].precision == pytest.approx(results["conteudo"].precision)


def test_users_with_few_ratings_are_ignored(ratings: pd.DataFrame) -> None:
    results = evaluate(
        ContentRecommender(DOCUMENTS), ratings, k=1, min_ratings=10
    )

    assert results["conteudo"].users == 0
    assert results["popularidade"].users == 0