"""Fretboard definition and fingering value object."""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Union


@dataclass(frozen=True)
class Fingering:
    """Immutable guitar chord fingering — 6-string fret positions."""

    frets: tuple[Union[int, str], ...]

    def __post_init__(self):
        if len(self.frets) != 6:
            raise ValueError("Fingering must have exactly 6 values for 6 strings.")

    def __str__(self) -> str:
        return f"EADGBe: {' '.join(map(str, self.frets))}"


class Fretboard:
    """Note positions on a standard-tuned 12-fret guitar."""

    NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    STANDARD_TUNING = {6: "E", 5: "A", 4: "D", 3: "G", 2: "B", 1: "E"}
    NUM_FRETS = 12

    def __init__(self):
        self._board = self._initialize_fretboard()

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

    def get_positions_of_note(self, note: str) -> List[Tuple[int, int]]:
        positions = []
        for string_num in self._board:
            for fret, fret_note in self._board[string_num].items():
                if fret_note == note:
                    positions.append((string_num, fret))
        return positions
