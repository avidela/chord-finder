"""Music theory service with curated spellings and formulas."""

from typing import Dict, List

from pychord import Chord

from domain.interfaces import TheoryService

_SPELLINGS: Dict[str, Dict[str, str]] = {
    "A": {
        "major": "A, C#, E",
        "minor": "A, C, E",
        "7": "A, C#, E, G",
        "maj7": "A, C#, E, G#",
        "min7": "A, C, E, G",
        "sus2": "A, B, E",
        "sus4": "A, D, E",
        "5": "A, E",
    },
    "C": {
        "major": "C, E, G",
        "minor": "C, Eb, G",
        "7": "C, E, G, Bb",
        "maj7": "C, E, G, B",
        "min7": "C, Eb, G, Bb",
        "sus2": "C, D, G",
        "sus4": "C, F, G",
        "5": "C, G",
    },
    "D": {
        "major": "D, F#, A",
        "minor": "D, F, A",
        "7": "D, F#, A, C",
        "maj7": "D, F#, A, C#",
        "min7": "D, F, A, C",
        "sus2": "D, E, A",
        "sus4": "D, G, A",
        "5": "D, A",
    },
    "E": {
        "major": "E, G#, B",
        "minor": "E, G, B",
        "7": "E, G#, B, D",
        "maj7": "E, G#, B, D#",
        "min7": "E, G, B, D",
        "sus2": "E, F#, B",
        "sus4": "E, A, B",
        "5": "E, B",
    },
    "F": {
        "major": "F, A, C",
        "minor": "F, Ab, C",
        "7": "F, A, C, Eb",
        "maj7": "F, A, C, E",
        "min7": "F, Ab, C, Eb",
        "sus2": "F, G, C",
        "sus4": "F, Bb, C",
        "5": "F, C",
    },
    "G": {
        "major": "G, B, D",
        "minor": "G, Bb, D",
        "7": "G, B, D, F",
        "maj7": "G, B, D, F#",
        "min7": "G, Bb, D, F",
        "sus2": "G, A, D",
        "sus4": "G, C, D",
        "5": "G, D",
    },
}

_PYCHORD_TO_UI = {
    "": "major",
    "m": "minor",
    "7": "7",
    "maj7": "maj7",
    "m7": "min7",
    "sus2": "sus2",
    "sus4": "sus4",
    "5": "5",
}

_FORMULAS = {
    "major": "Root, Major 3rd, Perfect 5th (1, 3, 5)",
    "minor": "Root, Minor 3rd, Perfect 5th (1, ♭3, 5)",
    "7": "Root, Major 3rd, Perfect 5th, Minor 7th (1, 3, 5, ♭7)",
    "maj7": "Root, Major 3rd, Perfect 5th, Major 7th (1, 3, 5, 7)",
    "min7": "Root, Minor 3rd, Perfect 5th, Minor 7th (1, ♭3, 5, ♭7)",
    "sus2": "Root, Major 2nd, Perfect 5th (1, 2, 5)",
    "sus4": "Root, Perfect 4th, Perfect 5th (1, 4, 5)",
    "5": "Root, Perfect 5th (1, 5) — power chord",
}

_QUALITIES = ["major", "minor", "7", "maj7", "min7", "sus2", "sus4", "5"]


class PychordTheoryService(TheoryService):
    """Provides music theory information using pychord."""

    def get_chord_spelling(self, chord_name: str) -> Dict:
        try:
            chord = Chord(chord_name)
            root = chord.root
            quality = str(chord.quality)
        except ValueError:
            raise ValueError(f"'{chord_name}' is not a valid chord name.") from None

        ui_quality = _PYCHORD_TO_UI.get(quality, quality)
        spelling = _SPELLINGS.get(root, {}).get(ui_quality)
        if not spelling:
            notes = chord.components()
            spelling = ", ".join(notes)
        formula = _FORMULAS.get(ui_quality, "Custom chord")

        return {
            "chord": chord_name,
            "root": root,
            "quality": ui_quality,
            "notes": chord.components(),
            "spelling": spelling,
            "formula": formula,
        }

    def get_available_qualities(self) -> List[str]:
        return _QUALITIES
