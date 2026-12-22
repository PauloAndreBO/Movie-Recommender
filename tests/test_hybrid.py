import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Genre, Movie, Rating, User
from app.recommendation.collaborative import CollaborativeRecommender
from app.recommendation.hybrid import blend


def test_blend_combines_both_rankings() -> None:
    content = [(1, 0.8), (2, 0.4)]
    collaborative = [(2, 0.5), (3, 0.25)]

    result = blend(content, collaborative, alpha=0.5, limit=10)

    assert [item.movie_id for item in result] == [2, 1, 3]
    assert result[0].score == pytest.approx(0.75)
    assert result[0].content == pytest.approx(0.25)
    assert result[0].collaborative == pytest.approx(0.5)


def test_blend_with_only_one_source() -> None:
    only_content = blend([(1, 0.8), (2, 0.4)], [], alpha=0.5, limit=10)
    only_collaborative = blend([], [(7, 0.2)], alpha=0.5, limit=10)

    assert [item.score for item in only_content] == pytest.approx([1.0, 0.5])
    assert only_collaborative[0].score == pytest.approx(1.0)
    assert only_collaborative[0].content == 0


def test_collaborative_recommends_co_rated_movies() -> None:
    ratings = pd.DataFrame(
        {
            "userId": [1, 1, 1, 2, 2, 2, 3, 3, 3],
            "movieId": [1, 2, 3] * 3,
            "rating": [5.0, 5.0, 1.0] * 3,
        }
    )
    model = CollaborativeRecommender(ratings, [1, 2, 3, 4], min_item_ratings=1)

    result = model.recommend({1: 2.0}, {1}, 10)

    assert [movie_id for movie_id, _ in result] == [2]
    assert result[0][1] == pytest.approx(1.0)
    assert model.closest(2, [1, 3]) == 1


def test_collaborative_ignores_rare_movies() -> None:
    ratings = pd.DataFrame(
        {
            "userId": [1, 1, 2, 2],
            "movieId": [1, 2, 1, 2],
            "rating": [5.0, 5.0, 4.0, 1.0],
        }
    )
    model = CollaborativeRecommender(ratings, [1, 2])  # mínimo padrão: 5

    assert model.recommend({1: 2.0}, {1}, 10) == []


def test_hybrid_uses_collaborative_signal(
    client: TestClient, db: Session, login
) -> None:
    x, y = Genre(id=1, name="X"), Genre(id=2, name="Y")
    db.add_all(
        [
            Movie(id=1, title="Alpha", year=1990, genres=[x]),
            Movie(id=2, title="Beta", year=2005, genres=[y]),
            Movie(id=3, title="Gamma", year=1991, genres=[x]),
        ]
    )
    # Cinco pessoas que gostaram de Alpha e Beta e não gostaram de Gamma.
    for n in range(5):
        user = User(name=f"Pessoa {n}", email=f"p{n}@example.com", password_hash="x")
        db.add(user)
        db.flush()
        for movie_id, score in ((1, 5.0), (2, 5.0), (3, 1.0)):
            db.add(Rating(user_id=user.id, movie_id=movie_id, score=score))
    db.commit()

    headers = login()
    client.put("/users/me/ratings/1", json={"score": 5}, headers=headers)
    body = client.get("/users/me/recommendations", headers=headers).json()
    reasons = {item["movie"]["id"]: item["reason"] for item in body}

    # Beta não tem nada em comum com Alpha pelo conteúdo: só o colaborativo a traz.
    assert set(reasons) == {2, 3}
    assert "Alpha" in reasons[2] and "também costuma gostar" in reasons[2]
    assert "Parecido com Alpha" in reasons[3]