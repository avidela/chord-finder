"""Chord service implementation using pychord."""

from typing import List

from pychord import Chord

from domain.interfaces import ChordService


class PyChordChordService(ChordService):
    """Resolves chord names to notes via the pychord library."""

    def get_notes(self, chord_name: str) -> List[str]:
        try:
            return Chord(chord_name).components()
        except ValueError as e:
            raise ValueError(f"'{chord_name}' is not a valid chord name.") from e
