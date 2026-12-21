from pydantic import BaseModel, ConfigDict


class GenreRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class MovieRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    year: int | None
    tmdb_id: int | None
    genres: list[GenreRead]


class MoviePage(BaseModel):
    items: list[MovieRead]
    total: int
    page: int
    size: int