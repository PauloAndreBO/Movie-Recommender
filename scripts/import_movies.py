from pathlib import Path

from app.core.database import Base, SessionLocal, engine
from app.services.importer import import_movies
from app.services.tag_importer import import_tags

DATASET_DIR = Path("data/ml-latest-small")


def main() -> None:
    if not (DATASET_DIR / "movies.csv").exists():
        raise SystemExit(f"Dataset não encontrado em {DATASET_DIR}.")

    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        movies = import_movies(db, DATASET_DIR)
        tags = import_tags(db, DATASET_DIR)

    print(f"Filmes importados: {movies}")
    print(f"Tags importadas: {tags}")


if __name__ == "__main__":
    main()