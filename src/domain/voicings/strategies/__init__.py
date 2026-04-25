"""Base strategy protocol and shared types for voicing scoring."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Protocol, runtime_checkable


@runtime_checkable
class VoicingLike(Protocol):
    """Anything with an id and a frets list — satisfies dict-like and
    DB-model voicings via the CandidateVoicing adapter."""

    id: int
    frets: list


@dataclass
class CandidateVoicing:
    """Normalised voicing used inside the scorer."""

    id: int
    frets: list
    name: str = ""
    fingers: tuple = ()
    insights: Optional[dict] = None

    @classmethod
    def from_any(cls, v: object) -> CandidateVoicing:
        if isinstance(v, CandidateVoicing):
            return v
        if isinstance(v, dict):
            frets = v.get("frets", v.get("voicing_frets", []))
            return cls(
                id=v.get("id", 0),
                frets=list(frets) if frets else [],
                name=v.get("name", ""),
                fingers=list(v.get("fingers", [])),
                insights=v.get("insights"),
            )
        # DB model or anything with .id and .frets
        return cls(
            id=int(getattr(v, "id", 0)),
            frets=list(getattr(v, "frets", [])),
            name=str(getattr(v, "name", "")),
            fingers=list(getattr(v, "fingers", [])),
            insights=getattr(v, "insights", None),
        )


class ScoringStrategy(ABC):
    """A single scoring dimension: each strategy returns a penalty or bonus
    for a candidate voicing. Positive = penalty, negative = bonus."""

    @abstractmethod
    def score(
        self,
        target_frets: list,
        anchor_frets: list,
        candidate: CandidateVoicing,
        context: dict,
    ) -> float: ...
