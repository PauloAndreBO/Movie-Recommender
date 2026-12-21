from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MovieTag(Base):
    __tablename__ = "movie_tags"

    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), primary_key=True)
    tag: Mapped[str] = mapped_column(String(255), primary_key=True)