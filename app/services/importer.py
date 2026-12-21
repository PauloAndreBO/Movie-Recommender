import re
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Genre, Movie

YEAR_PATTERN = re.compile(r"\s*\((\d{4})\)\s*$")
ARTICLE_PATTERN = re.compile(r"^(.*), (The|A|An)( \(.*\))?$")


def parse_title(raw_title: str) -> tuple[str, int | None]:
    """Converte 'Matrix, The (1999)' em ('The Matrix', 1999)."""
    title = raw_title.strip()
    year = None

    year_match = YEAR_PATTERN.search(title)
    if year_match:
        year = int(year_match.group(1))
        title = title[: year_match.start()]

    article_match = ARTICLE_PATTERN.match(title)
    if article_match:
        name, article, extra = article_match.groups()
        title = f"{article} {name}{extra or ''}"

    return title, year


def import_movies(db: Session, dataset_dir: Path) -> int:
    """Importa os filmes ainda não cadastrados e retorna a quantidade."""
    movies = pd.read_csv(dataset_dir / "movies.csv")
    links = pd.read_csv(dataset_dir / "links.csv")
    data = movies.merge(links[["movieId", "tmdbId"]], on="movieId", how="left")

    existing_ids = set(db.scalars(select(Movie.id)))
    genres = {genre.name: genre for genre in db.scalars(select(Genre))}
    created = 0

    for row in data.itertuples(index=False):
        movie_id = int(row.movieId)
        if movie_id in existing_ids:
            continue

        title, year = parse_title(row.title)
        movie = Movie(
            id=movie_id,
            title=title,
            year=year,
            tmdb_id=None if pd.isna(row.tmdbId) else int(row.tmdbId),
        )
        for name in row.genres.split("|"):
            if name == "(no genres listed)":
                continue
            if name not in genres:
                genres[name] = Genre(name=name)
            movie.genres.append(genres[name])

        db.add(movie)
        existing_ids.add(movie_id)
        created += 1

    db.commit()
    return created