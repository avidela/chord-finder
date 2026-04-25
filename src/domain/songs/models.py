"""Song, user, and songbook ORM models."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from domain.voicings.models import ChordVoicing
from infrastructure.persistence.base import db

# ── Association table ────────────────────────────────────────────

songbook_songs = Table(
    "songbook_songs",
    db.Model.metadata,
    Column("songbook_id", ForeignKey("songbooks.id"), primary_key=True),
    Column("song_id", ForeignKey("songs.id"), primary_key=True),
    Column("position", Integer, default=0),
)


# ── Models ───────────────────────────────────────────────────────


class User(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)

    songs: Mapped[list["Song"]] = relationship(back_populates="user")
    songbooks: Mapped[list["Songbook"]] = relationship(back_populates="user")


class Song(db.Model):
    __tablename__ = "songs"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    key: Mapped[str] = mapped_column(String(20), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="songs")
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    initial_voicing_id: Mapped[int | None] = mapped_column(
        ForeignKey("chord_voicings.id"), nullable=True
    )
    initial_voicing: Mapped["ChordVoicing | None"] = relationship()
    progression: Mapped[list | None] = mapped_column(JSON, nullable=True)


class Songbook(db.Model):
    __tablename__ = "songbooks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="songbooks")

    songs: Mapped[list["Song"]] = relationship(
        secondary=songbook_songs,
        order_by=songbook_songs.c.position,
    )
