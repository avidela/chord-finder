from typing import List

from pychord import Chord

from services import ChordService


class PyChordChordService(ChordService):
    """A ChordService implementation that uses the pychord library."""

    def get_notes(self, chord_name: str) -> List[str]:
        """
        Parses a chord name and returns its constituent notes using pychord.

        Raises:
            ValueError: If pychord cannot parse the chord name.
        """
        try:
            chord = Chord(chord_name)
            return chord.components()
        except ValueError as e:
            # Re-raise as a standard ValueError to conform to the interface.
            raise ValueError(f"'{chord_name}' is not a valid chord name.") from e
