from pydantic import BaseModel

from app.schemas.movie import MovieRead


class RecommendationRead(BaseModel):
    movie: MovieRead
    similarity: float
    reason: str