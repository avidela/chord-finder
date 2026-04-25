"""Voicing data models."""

from dataclasses import dataclass
from typing import List, Union

from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.persistence.base import db


@dataclass(frozen=True)
class VoicingRef:
    """Lightweight voicing ref not bound to the database."""

    id: int
    root: str
    quality: str
    name: str
    frets: List[Union[int, str]]
    fingers: List[Union[int, str]]


class ChordVoicing(db.Model):
    """Persisted chord voicing — the canonical store for seeded voicings."""

    __tablename__ = "chord_voicings"

    id: Mapped[int] = mapped_column(primary_key=True)
    root: Mapped[str] = mapped_column(String(10), nullable=False)
    quality: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    frets: Mapped[list] = mapped_column(JSON, nullable=False)
    fingers: Mapped[list] = mapped_column(JSON, nullable=False)
    insights: Mapped[dict | None] = mapped_column(JSON, nullable=True)
