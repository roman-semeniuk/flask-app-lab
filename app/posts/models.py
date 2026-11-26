from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from app import db


class Post(db.Model):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(db.String(150), nullable=False)
    content: Mapped[str] = mapped_column(db.Text, nullable=False)
    posted: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.now)
    category: Mapped[Optional[str]] = mapped_column(
        db.Enum("news", "publication", "tech", "other", name="post_category"),
        nullable=True,
    )
    is_active: Mapped[Optional[bool]] = mapped_column(db.Boolean, default=True)
    author: Mapped[Optional[str]] = mapped_column(db.String(20), default="Anonymous")

    def __repr__(self):
        return f"<Post(title={self.title})>"
