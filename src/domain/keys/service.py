"""Diatonic key service — chords in a key and common progressions."""

from typing import Dict, List

from domain.interfaces import KeyService

_DIATONIC_NUMERALS = ["I", "ii", "iii", "IV", "V", "vi", "vii°"]
_CAGED_KEYS = ["C", "G", "D", "A", "E", "F"]

_PROGRESSIONS = [
    {"name": "I–IV–V–I", "numerals": ["I", "IV", "V", "I"]},
    {"name": "I–V–vi–IV", "numerals": ["I", "V", "vi", "IV"]},
    {"name": "ii–V–I", "numerals": ["ii", "V", "I"]},
    {"name": "I–vi–IV–V", "numerals": ["I", "vi", "IV", "V"]},
    {"name": "I–IV–vi–V", "numerals": ["I", "IV", "vi", "V"]},
    {
        "name": "12-Bar Blues",
        "numerals": ["I", "I", "I", "I", "IV", "IV", "I", "I", "V", "IV", "I", "V"],
    },
]

_KEY_DIATONIC = {
    "C": [
        ("C", "maj"),
        ("D", "min"),
        ("E", "min"),
        ("F", "maj"),
        ("G", "maj"),
        ("A", "min"),
        ("B", "dim"),
    ],
    "G": [
        ("G", "maj"),
        ("A", "min"),
        ("B", "min"),
        ("C", "maj"),
        ("D", "maj"),
        ("E", "min"),
        ("F#", "dim"),
    ],
    "D": [
        ("D", "maj"),
        ("E", "min"),
        ("F#", "min"),
        ("G", "maj"),
        ("A", "maj"),
        ("B", "min"),
        ("C#", "dim"),
    ],
    "A": [
        ("A", "maj"),
        ("B", "min"),
        ("C#", "min"),
        ("D", "maj"),
        ("E", "maj"),
        ("F#", "min"),
        ("G#", "dim"),
    ],
    "E": [
        ("E", "maj"),
        ("F#", "min"),
        ("G#", "min"),
        ("A", "maj"),
        ("B", "maj"),
        ("C#", "min"),
        ("D#", "dim"),
    ],
    "F": [
        ("F", "maj"),
        ("G", "min"),
        ("A", "min"),
        ("Bb", "maj"),
        ("C", "maj"),
        ("D", "min"),
        ("E", "dim"),
    ],
}

_QUALITY_TO_UI = {"maj": "major", "min": "minor", "dim": "diminished"}


class DiatonicKeyService(KeyService):
    """Provides diatonic chords for a key and common progressions."""

    def get_diatonic_chords(self, key: str) -> Dict:
        chords = _KEY_DIATONIC.get(key.upper())
        if not chords:
            raise ValueError(
                f"Key '{key}' is not supported. Try: {', '.join(_CAGED_KEYS)}"
            )

        diatonic_chords = []
        for i, (root, qual) in enumerate(chords):
            diatonic_chords.append(
                {
                    "numeral": _DIATONIC_NUMERALS[i],
                    "root": root,
                    "quality": _QUALITY_TO_UI.get(qual, qual),
                }
            )

        return {"key": key.upper(), "diatonic_chords": diatonic_chords}

    def get_common_progressions(self) -> List[Dict]:
        return _PROGRESSIONS
