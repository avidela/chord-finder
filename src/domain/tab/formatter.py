"""Tab-style string formatter for guitar fingerings."""

from domain.fretboard.models import Fingering
from domain.interfaces import TabFormatter


class TabStyleFormatter(TabFormatter):
    """Formats a Fingering into a classic multi-line text-based tab."""

    def format(self, fingering: Fingering) -> str:
        strings = ["e", "B", "G", "D", "A", "E"]
        tab_lines = []
        for i, fret in enumerate(reversed(fingering.frets)):
            tab_lines.append(f"{strings[i]}|---{fret}---|")
        return "\n".join(tab_lines)
