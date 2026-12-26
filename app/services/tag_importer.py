from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Movie, MovieTag


def import_tags(db: Session, dataset_dir: Path) -> int:
    """Importa as tags ainda não cadastradas e retorna a quantidade."""
    data = pd.read_csv(dataset_dir / "tags.csv").dropna(subset=["tag"])
    tags = data["tag"].astype(str).str.strip().str.lower()
    pairs = set(zip(data["movieId"].tolist(), tags, strict=True))

    existing = {(t.movie_id, t.tag) for t in db.scalars(select(MovieTag))}
    movie_ids = set(db.scalars(select(Movie.id)))
    new_tags = [
        MovieTag(movie_id=movie_id, tag=tag)
        for movie_id, tag in sorted(pairs - existing)
        if tag and movie_id in movie_ids
    ]

    db.add_all(new_tags)
    db.commit()
    return len(new_tags)