from pathlib import Path

import pandas as pd

from app.core.database import SessionLocal
from app.recommendation.content import ContentRecommender
from app.recommendation.evaluation import evaluate
from app.recommendation.hybrid import HYBRID_ALPHA
from app.repositories import recommendation as repository

DATASET_DIR = Path("data/ml-latest-small")
K = 10


def main() -> None:
    ratings_file = DATASET_DIR / "ratings.csv"
    if not ratings_file.exists():
        raise SystemExit(f"Dataset não encontrado em {DATASET_DIR}.")

    with SessionLocal() as db:
        documents = repository.load_documents(db)
    if not any(documents.values()):
        raise SystemExit("Catálogo vazio. Rode: python -m scripts.import_movies")

    results = evaluate(
        ContentRecommender(documents), pd.read_csv(ratings_file), k=K
    )

    print(f"Avaliação offline: top-{K}, divisão temporal 80/20")
    print(f"Peso do conteúdo no híbrido: {HYBRID_ALPHA}")
    print(f"Usuários avaliados: {results['conteudo'].users}\n")
    print(f"{'Método':<14}{'Precisão':>10}{'Revocação':>11}{'Acerto':>9}{'Cobertura':>11}")
    for name, metrics in results.items():
        print(
            f"{name:<14}{metrics.precision:>10.3f}{metrics.recall:>11.3f}"
            f"{metrics.hit_rate:>9.3f}{metrics.coverage:>11.3f}"
        )


if __name__ == "__main__":
    main()