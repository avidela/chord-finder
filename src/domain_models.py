from dataclasses import dataclass
from typing import Union
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from sqlalchemy import String, Integer, ForeignKey, JSON


@dataclass(frozen=True)
class Fingering:
    """
    Represents a single, immutable guitar chord fingering for business logic.
    Uses a tuple to ensure immutability, making it hashable.
    """
    frets: tuple[Union[int, str], ...]

    def __post_init__(self):
        if len(self.frets) != 6:
            raise ValueError("Fingering must have exactly 6 values for 6 strings.")

    def __str__(self) -> str:
        return f"EADGBe: {' '.join(map(str, self.frets))}"


# --- Persistence Models ---

# Create a base class for declarative models
class Base(DeclarativeBase):
  pass

# Initialize SQLAlchemy without an app, will be connected in the app factory
db = SQLAlchemy(model_class=Base)


class User(db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)

    songs: Mapped[list["Song"]] = db.relationship(back_populates="user")


class ChordVoicing(db.Model):
    __tablename__ = "chord_voicings"
    id: Mapped[int] = mapped_column(primary_key=True)
    root: Mapped[str] = mapped_column(String(10), nullable=False)
    quality: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    frets: Mapped[list] = mapped_column(JSON, nullable=False)
    fingers: Mapped[list] = mapped_column(JSON, nullable=False)


class Song(db.Model):
    __tablename__ = "songs"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    key: Mapped[str] = mapped_column(String(20), nullable=False)
    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = db.relationship(back_populates="songs")

    initial_voicing_id: Mapped[int] = mapped_column(ForeignKey("chord_voicings.id"), nullable=True)
    initial_voicing: Mapped["ChordVoicing"] = db.relationship()
    
    progression: Mapped[list] = mapped_column(JSON, nullable=True)
