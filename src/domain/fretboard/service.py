"""Fretting service — finds all valid fingerings for a set of notes."""

import itertools
from typing import List, Set

from domain.fretboard.models import Fingering, Fretboard
from domain.interfaces import FrettingService, PlayabilityFilter


class StandardTuningFrettingService(FrettingService):
    """Finds chord fingerings on a standard-tuned guitar."""

    def __init__(self, playability_filters: List[PlayabilityFilter]):
        self._fretboard = Fretboard()
        self._filters = playability_filters

    def find_fingerings(self, notes: List[str]) -> List[Fingering]:
        if not notes:
            return []

        note_positions_by_string = {s: [] for s in range(1, 7)}
        for string in range(1, 7):
            options = set()
            for note in notes:
                for fret, fret_note in self._fretboard._board[string].items():
                    if fret_note == note:
                        options.add(fret)
            note_positions_by_string[string] = list(options) + ["x"]

        string_options = [
            note_positions_by_string[i]
            for i in sorted(note_positions_by_string.keys(), reverse=True)
        ]
        all_combinations = itertools.product(*string_options)

        valid_fingerings: Set[Fingering] = set()
        for combo in all_combinations:
            fingering = Fingering(frets=combo)
            if all(f == "x" for f in fingering.frets):
                continue
            present_notes = set()
            for i, fret in enumerate(fingering.frets):
                if fret != "x":
                    string_num = 6 - i
                    present_notes.add(self._fretboard.get_note(string_num, fret))
            if not set(notes).issubset(present_notes):
                continue
            if all(f.is_playable(fingering) for f in self._filters):
                valid_fingerings.add(fingering)

        return self._sort_fingerings(list(valid_fingerings))

    @staticmethod
    def _sort_fingerings(fingerings: List[Fingering]) -> List[Fingering]:
        return sorted(
            fingerings,
            key=lambda f: (
                sum(fr for fr in f.frets if isinstance(fr, int)),
                tuple(-1 if item == "x" else item for item in f.frets),
            ),
        )
