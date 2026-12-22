from pathlib import Path

import pandas as pd

from app.core.database import SessionLocal
from app.recommendation.content import ContentRecommender
from app.recommendation.evaluation import evaluate
from app.repositories import recommendation as repository

DATASET_DIR = Path("data/ml-latest-small")
K = 10
# 0.0 = só colaborativo; 1.0 = só conteúdo.
ALPHAS = (0.0, 0.1, 0.2, 0.3, 0.5)


def main() -> None:
    ratings_file = DATASET_DIR / "ratings.csv"
    if not ratings_file.exists():
        raise SystemExit(f"Dataset não encontrado em {DATASET_DIR}.")

    with SessionLocal() as db:
        documents = repository.load_documents(db)
    if not any(documents.values()):
        raise SystemExit("Catálogo vazio. Rode: python -m scripts.import_movies")

    recommender = ContentRecommender(documents)
    ratings = pd.read_csv(ratings_file)

    print(f"Híbrido, top-{K}: peso do conteúdo (alpha) x métricas\n")
    print(f"{'Alpha':<8}{'Precisão':>10}{'Revocação':>11}{'Acerto':>9}{'Cobertura':>11}")
    for alpha in ALPHAS:
        metrics = evaluate(recommender, ratings, k=K, alpha=alpha)["hibrido"]
        print(
            f"{alpha:<8}{metrics.precision:>10.3f}{metrics.recall:>11.3f}"
            f"{metrics.hit_rate:>9.3f}{metrics.coverage:>11.3f}"
        )


if __name__ == "__main__":
    main()