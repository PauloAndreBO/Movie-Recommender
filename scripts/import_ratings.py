from pathlib import Path

from app.core.database import Base, SessionLocal, engine
from app.services.rating_importer import import_ratings

DATASET_DIR = Path("data/ml-latest-small")


def main() -> None:
    if not (DATASET_DIR / "ratings.csv").exists():
        raise SystemExit(f"Dataset não encontrado em {DATASET_DIR}.")

    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        users, ratings = import_ratings(db, DATASET_DIR)

    print(f"Usuários criados: {users}")
    print(f"Avaliações importadas: {ratings}")


if __name__ == "__main__":
    main()