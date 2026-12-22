from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from app.schemas.recommendation import RecommendationRead


class NaturalSearchRequest(BaseModel):
    query: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=300)
    ]
    limit: int = Field(10, ge=1, le=50)


class SearchInterpretation(BaseModel):
    """Como a IA entendeu o pedido, já validado contra o catálogo."""

    genres: list[str]
    keywords: list[str]
    year_min: int | None
    year_max: int | None
    reference_movies: list[str]
    unmatched_references: list[str]


class NaturalSearchResult(BaseModel):
    interpretation: SearchInterpretation
    results: list[RecommendationRead]