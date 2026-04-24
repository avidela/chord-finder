"""Playability filters for guitar fingerings."""

from domain.fretboard.models import Fingering
from domain.interfaces import PlayabilityFilter


class FretSpanFilter(PlayabilityFilter):
    """Rejects fingerings whose fret span exceeds a maximum."""

    def __init__(self, max_span: int = 4):
        self._max_span = max_span

    def is_playable(self, fingering: Fingering) -> bool:
        frets_used = [f for f in fingering.frets if isinstance(f, int) and f > 0]
        if not frets_used:
            return True
        span = max(frets_used) - min(frets_used)
        return span <= self._max_span
