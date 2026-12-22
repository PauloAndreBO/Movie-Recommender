import secrets
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Movie, Rating, User

EMAIL_DOMAIN = "movielens.invalid"


def import_ratings(db: Session, dataset_dir: Path) -> tuple[int, int]:
    """Importa as avaliações do MovieLens como usuários sintéticos.

    Esses usuários não conseguem fazer login: a senha é aleatória e descartada.
    Retorna (usuários criados, avaliações importadas).
    """
    data = pd.read_csv(dataset_dir / "ratings.csv")
    movie_ids = set(db.scalars(select(Movie.id)))
    data = data[data["movieId"].isin(movie_ids)]

    emails = {
        int(user): f"movielens-{int(user)}@{EMAIL_DOMAIN}"
        for user in data["userId"].unique()
    }
    known = {email: user_id for email, user_id in db.execute(select(User.email, User.id))}

    password_hash = hash_password(secrets.token_hex(32))
    new_users = [
        User(name=f"MovieLens {user}", email=email, password_hash=password_hash)
        for user, email in emails.items()
        if email not in known
    ]
    db.add_all(new_users)
    db.flush()
    known.update({user.email: user.id for user in new_users})
    user_ids = {user: known[email] for user, email in emails.items()}

    done = {(user_id, movie_id) for user_id, movie_id in db.execute(
        select(Rating.user_id, Rating.movie_id)
    )}

    rows = []
    for row in data.itertuples(index=False):
        user_id, movie_id = user_ids[int(row.userId)], int(row.movieId)
        if (user_id, movie_id) in done:
            continue
        moment = datetime.fromtimestamp(int(row.timestamp), timezone.utc)
        rows.append(
            {
                "user_id": user_id,
                "movie_id": movie_id,
                "score": float(row.rating),
                "created_at": moment,
                "updated_at": moment,
            }
        )

    if rows:
        db.execute(insert(Rating), rows)
    db.commit()
    return len(new_users), len(rows)