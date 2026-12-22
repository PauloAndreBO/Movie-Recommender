from threading import Lock

from sqlalchemy.orm import Session

from app.models import User
from app.recommendation.content import ContentRecommender
from app.repositories import recommendation as repository

LIKED_SCORE = 3.5

_lock = Lock()
_cache: tuple[tuple[int, int, int], ContentRecommender] | None = None


def clear_cache() -> None:
    global _cache
    with _lock:
        _cache = None


def get_recommender(db: Session) -> ContentRecommender | None:
    """Devolve o modelo em cache e o recria se o catálogo mudou."""
    global _cache
    signature = repository.catalog_signature(db)
    with _lock:
        if _cache is None or _cache[0] != signature:
            documents = repository.load_documents(db)
            if not any(documents.values()):
                return None
            _cache = (signature, ContentRecommender(documents))
        return _cache[1]


def similar_movies(db: Session, movie_id: int, limit: int) -> list[dict]:
    recommender = get_recommender(db)
    if recommender is None or not recommender.has_features(movie_id):
        return []

    ranked = recommender.similar(movie_id, limit)
    movies = repository.get_movies(db, [item_id for item_id, _ in ranked])
    return [
        {
            "movie": movies[item_id],
            "similarity": round(score, 4),
            "reason": "Gêneros, época ou tags em comum.",
        }
        for item_id, score in ranked
    ]


def recommend_for_user(db: Session, user: User, limit: int) -> list[dict]:
    recommender = get_recommender(db)
    if recommender is None:
        return []

    ratings = repository.get_user_ratings(db, user.id)
    liked = {r.movie_id: r for r in ratings if r.score >= LIKED_SCORE}
    favorites = [genre.name for genre in user.favorite_genres]

    ranked = recommender.recommend(
        weights={movie_id: r.score - 3 for movie_id, r in liked.items()},
        genre_terms=[repository.genre_term(name) for name in favorites],
        exclude={r.movie_id for r in ratings},
        limit=limit,
    )

    movies = repository.get_movies(db, [movie_id for movie_id, _ in ranked])
    results = []
    for movie_id, score in ranked:
        source = recommender.closest(movie_id, list(liked))
        if source is None:
            reason = f"Combina com seus gêneros favoritos: {', '.join(favorites)}."
        else:
            rating = liked[source]
            reason = (
                f"Parecido com {rating.movie.title}, "
                f"que você avaliou com {rating.score:g}."
            )
        results.append(
            {"movie": movies[movie_id], "similarity": round(score, 4), "reason": reason}
        )
    return results