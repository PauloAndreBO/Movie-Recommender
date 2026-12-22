from pydantic import BaseModel

from app.schemas.movie import MovieRead


class RecommendationRead(BaseModel):
    movie: MovieRead
    similarity: float
    reason: str
    ai_explained: bool = False  # True quando o motivo foi escrito pela IA