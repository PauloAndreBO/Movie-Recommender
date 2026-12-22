from threading import Lock

from sqlalchemy.orm import Session

from app.models import Rating, User
from app.recommendation.collaborative import CollaborativeRecommender
from app.recommendation.content import ContentRecommender
from app.recommendation.hybrid import CANDIDATES, HYBRID_ALPHA, Blended, blend
from app.repositories import recommendation as repository

LIKED_SCORE = 3.5

_lock = Lock()
_cache: tuple[tuple[int, int, int], ContentRecommender] | None = None
_collaborative_cache: (
    tuple[ContentRecommender, tuple, CollaborativeRecommender | None] | None
) = None


def clear_cache() -> None:
    global _cache, _collaborative_cache
    with _lock:
        _cache = None
        _collaborative_cache = None


def get_recommender(db: Session) -> ContentRecommender | None:
    """Devolve o modelo de conteúdo em cache e o recria se o catálogo mudou."""
    global _cache
    signature = repository.catalog_signature(db)
    with _lock:
        if _cache is None or _cache[0] != signature:
            documents = repository.load_documents(db)
            if not any(documents.values()):
                return None
            _cache = (signature, ContentRecommender(documents))
        return _cache[1]


def get_collaborative(
    db: Session, recommender: ContentRecommender
) -> CollaborativeRecommender | None:
    """Modelo colaborativo em cache, refeito quando as avaliações mudam."""
    global _collaborative_cache
    signature = repository.ratings_signature(db)
    with _lock:
        cached = _collaborative_cache
        if cached is None or cached[0] is not recommender or cached[1] != signature:
            interactions = repository.load_interactions(db)
            model = (
                None
                if interactions.empty
                else CollaborativeRecommender(interactions, recommender.ids)
            )
            _collaborative_cache = (recommender, signature, model)
            return model
        return cached[2]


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


def _explain(
    item: Blended,
    recommender: ContentRecommender,
    collaborative: CollaborativeRecommender | None,
    liked: dict[int, Rating],
    favorites: list[str],
) -> str:
    if collaborative is not None and item.collaborative > item.content:
        source = collaborative.closest(item.movie_id, list(liked))
        if source is not None:
            title = liked[source].movie.title
            return f"Quem gostou de {title} também costuma gostar deste filme."

    source = recommender.closest(item.movie_id, list(liked))
    if source is not None:
        rating = liked[source]
        return (
            f"Parecido com {rating.movie.title}, "
            f"que você avaliou com {rating.score:g}."
        )
    if favorites:
        return f"Combina com seus gêneros favoritos: {', '.join(favorites)}."
    return "Recomendado para o seu perfil."


def recommend_for_user(db: Session, user: User, limit: int) -> list[dict]:
    """Recomendação híbrida: conteúdo + comportamento de outros usuários."""
    recommender = get_recommender(db)
    if recommender is None:
        return []

    ratings = repository.get_user_ratings(db, user.id)
    liked = {r.movie_id: r for r in ratings if r.score >= LIKED_SCORE}
    favorites = [genre.name for genre in user.favorite_genres]
    weights = {movie_id: r.score - 3 for movie_id, r in liked.items()}
    exclude = {r.movie_id for r in ratings}

    content = recommender.recommend(
        weights,
        [repository.genre_term(name) for name in favorites],
        exclude,
        CANDIDATES,
    )
    collaborative = get_collaborative(db, recommender)
    collaborative_ranked = (
        collaborative.recommend(weights, exclude, CANDIDATES) if collaborative else []
    )

    blended = blend(content, collaborative_ranked, HYBRID_ALPHA, limit)
    movies = repository.get_movies(db, [item.movie_id for item in blended])
    return [
        {
            "movie": movies[item.movie_id],
            "similarity": round(item.score, 4),
            "reason": _explain(item, recommender, collaborative, liked, favorites),
        }
        for item in blended
    ]