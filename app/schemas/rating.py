from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.movie import MovieRead


class RatingWrite(BaseModel):
    score: float = Field(ge=0.5, le=5, multiple_of=0.5)


class RatingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    score: float
    created_at: datetime
    updated_at: datetime
    movie: MovieRead


class RatingPage(BaseModel):
    items: list[RatingRead]
    total: int
    page: int
    size: int