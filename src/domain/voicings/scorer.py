"""Voicing scorer that composes independent scoring strategies."""

from typing import Optional

from domain.voicings.strategies import CandidateVoicing, ScoringStrategy
from domain.voicings.strategies.character_bias import CharacterBiasStrategy
from domain.voicings.strategies.fret_distance import FretDistanceStrategy
from domain.voicings.strategies.memory_bonus import MemoryBonusStrategy
from domain.voicings.strategies.shape_continuity import ShapeContinuityStrategy
from domain.voicings.strategies.string_count import StringCountStrategy

_DEFAULT_STRATEGIES: list[ScoringStrategy] = [
    FretDistanceStrategy(),
    StringCountStrategy(),
    CharacterBiasStrategy(),
    MemoryBonusStrategy(),
    ShapeContinuityStrategy(),
]


class VoicingScorer:
    """Selects the best voicing by summing independent strategy scores."""

    def __init__(self, strategies: Optional[list[ScoringStrategy]] = None) -> None:
        self._strategies = strategies or _DEFAULT_STRATEGIES

    @staticmethod
    def filter_voicings(
        voicings: list,
        fret_min: int | None = None,
        fret_max: int | None = None,
        min_strings: int = 0,
        max_strings: int = 6,
    ) -> list:
        """Apply fret range and string count filters."""
        filtered = []
        for v in voicings:
            frets = list(v.frets)
            frets_int = [-1 if f == "x" else int(f) for f in frets]
            fretted = [f for f in frets_int if f > 0]
            sc = sum(1 for f in frets_int if f >= 0)
            if fret_min is not None and fretted and min(fretted) < fret_min:
                continue
            if fret_max is not None and fretted and max(fretted) > fret_max:
                continue
            if sc < min_strings or sc > max_strings:
                continue
            filtered.append(v)
        return filtered

    def select_best(
        self,
        target: object,
        anchor: object,
        options: list[object],
        character: str = "intimate",
        memory_voicing_id: int | None = None,
        preferred_strings: set[int] | None = None,
    ) -> int:
        """Score every option and return the best voicing's id."""
        target_voicing = CandidateVoicing.from_any(target)
        anchor_voicing = CandidateVoicing.from_any(anchor)
        context: dict = {
            "character": character,
            "memory_voicing_id": memory_voicing_id,
            "preferred_strings": preferred_strings,
        }

        best_id: int | None = None
        low_score = float("inf")

        for candidate in options:
            normalised = CandidateVoicing.from_any(candidate)
            total = sum(
                s.score(target_voicing.frets, anchor_voicing.frets, normalised, context)
                for s in self._strategies
            )

            if total < low_score:
                low_score = total
                best_id = normalised.id

        if best_id is None:
            first = CandidateVoicing.from_any(options[0])
            best_id = first.id
        return best_id
