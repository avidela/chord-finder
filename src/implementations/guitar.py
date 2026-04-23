import itertools
from typing import Dict, List, Set

from domain_models import Fingering
from services import FrettingService, PlayabilityFilter

# --- Fretboard Definition ---


class Fretboard:
    """Represents the notes on a standard-tuned guitar."""

    NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    STANDARD_TUNING = {6: "E", 5: "A", 4: "D", 3: "G", 2: "B", 1: "E"}
    NUM_FRETS = 12

    def __init__(self):
        self._board: Dict[int, Dict[int, str]] = self._initialize_fretboard()

    def _initialize_fretboard(self) -> Dict[int, Dict[int, str]]:
        board = {}
        for string, open_note in self.STANDARD_TUNING.items():
            board[string] = {}
            start_index = self.NOTES.index(open_note)
            for fret in range(self.NUM_FRETS + 1):
                note_index = (start_index + fret) % len(self.NOTES)
                board[string][fret] = self.NOTES[note_index]
        return board

    def get_note(self, string: int, fret: int) -> str:
        return self._board[string][fret]

    def get_positions_of_note(self, note: str) -> List[tuple[int, int]]:
        positions = []
        for string_num in self._board:
            for fret, fret_note in self._board[string_num].items():
                if fret_note == note:
                    positions.append((string_num, fret))
        return positions


# --- Playability Filter ---


class FretSpanFilter(PlayabilityFilter):
    """A filter that checks if the fret span of a chord is playable."""

    def __init__(self, max_span: int = 4):
        self._max_span = max_span

    def is_playable(self, fingering: Fingering) -> bool:
        frets_used = [f for f in fingering.frets if isinstance(f, int) and f > 0]
        if not frets_used:
            return True  # Open chords are always playable in this context

        span = max(frets_used) - min(frets_used)
        return span <= self._max_span


# --- Fretting Service Implementation ---


class StandardTuningFrettingService(FrettingService):
    """
    Finds chord fingerings on a standard-tuned guitar.
    """

    def __init__(self, playability_filters: List[PlayabilityFilter]):
        self._fretboard = Fretboard()
        self._filters = playability_filters

    def find_fingerings(self, notes: List[str]) -> List[Fingering]:
        if not notes:
            return []

        note_positions_by_string: Dict[int, List] = {s: [] for s in range(1, 7)}
        for string in range(1, 7):
            options = set()
            for note in notes:
                # Find where the note appears on this string
                for fret, fret_note in self._fretboard._board[string].items():
                    if fret_note == note:
                        options.add(fret)
            # Also add 'x' for the muted string option
            note_positions_by_string[string] = list(options) + ["x"]

        # Generate all combinations, from string E(6) to e(1)
        string_options = [
            note_positions_by_string[i]
            for i in sorted(note_positions_by_string.keys(), reverse=True)
        ]
        all_combinations = itertools.product(*string_options)

        valid_fingerings: Set[Fingering] = set()
        for combo in all_combinations:
            fingering = Fingering(frets=combo)

            # Rule 1: Must not be all muted
            if all(f == "x" for f in fingering.frets):
                continue

            # Rule 2: All notes of the chord must be present
            present_notes = set()
            for i, fret in enumerate(fingering.frets):
                if fret != "x":
                    string_num = 6 - i
                    present_notes.add(self._fretboard.get_note(string_num, fret))

            if not set(notes).issubset(present_notes):
                continue

            # Rule 3: Must be playable according to all filters
            if all(f.is_playable(fingering) for f in self._filters):
                valid_fingerings.add(fingering)

        # Sort for consistent output
        return self._sort_fingerings(list(valid_fingerings))

    def _sort_fingerings(self, fingerings: List[Fingering]) -> List[Fingering]:
        return sorted(
            fingerings,
            key=lambda f: (
                sum(fr for fr in f.frets if isinstance(fr, int)),
                tuple(-1 if item == "x" else item for item in f.frets),
            ),
        )
