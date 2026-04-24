"""Song and user ORM models."""

from __future__ import annotations

from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from domain.voicings.models import ChordVoicing
from infrastructure.persistence.base import db


class User(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    songs: Mapped[list["Song"]] = db.relationship(back_populates="user")


class Song(db.Model):
    __tablename__ = "songs"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    key: Mapped[str] = mapped_column(String(20), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = db.relationship(back_populates="songs")
    initial_voicing_id: Mapped[int] = mapped_column(
        ForeignKey("chord_voicings.id"), nullable=True
    )
    initial_voicing: Mapped["ChordVoicing"] = db.relationship()
    progression: Mapped[list] = mapped_column(JSON, nullable=True)
