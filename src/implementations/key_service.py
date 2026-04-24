from typing import List, Dict

from services import KeyService

# Scale degree pattern for major keys: I, ii, iii, IV, V, vi, vii°
_MAJOR_SCALE_PATTERN = [
    ("I", "major"),
    ("ii", "minor"),
    ("iii", "minor"),
    ("IV", "major"),
    ("V", "major"),
    ("vi", "minor"),
    ("vii°", "dim"),
]

_CHROMATIC = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_MAJOR_STEPS = [2, 2, 1, 2, 2, 2, 1]  # whole, whole, half, whole, whole, whole, half

_COMMON_PROGRESSIONS = [
    {
        "name": "The Pop Smash",
        "numerals": ["I", "V", "vi", "IV"],
        "desc": "The most famous progression. Used in thousands of hits.",
    },
    {
        "name": "Classic Rock & Blues",
        "numerals": ["I", "IV", "V", "I"],
        "desc": "The foundation of rock and roll.",
    },
    {
        "name": "Jazz Turnaround",
        "numerals": ["I", "vi", "ii", "V"],
        "desc": "Classic jazz progression. Great for intros and endings.",
    },
    {
        "name": "The Sensitive One",
        "numerals": ["vi", "IV", "I", "V"],
        "desc": "Emotional, minor-heavy. Common in ballads and pop-rock.",
    },
    {
        "name": "Soul / Gospel",
        "numerals": ["I", "IV", "I", "V"],
        "desc": "Simple but powerful. Used in blues, gospel, and early rock.",
    },
]


class DiatonicKeyService(KeyService):
    """Computes diatonic chords for a given major key."""

    def get_diatonic_chords(self, key: str) -> Dict:
        scale_notes = self._build_major_scale(key)
        diatonic = []
        for (numeral, quality), root in zip(_MAJOR_SCALE_PATTERN, scale_notes):
            diatonic.append({
                "numeral": numeral,
                "root": root,
                "quality": quality,
                "name": f"{root}{'m' if quality == 'minor' else ''}",
            })
        return {"key": key, "type": "major", "diatonic_chords": diatonic}

    def get_common_progressions(self) -> List[Dict]:
        return _COMMON_PROGRESSIONS

    @staticmethod
    def _build_major_scale(root: str) -> List[str]:
        try:
            idx = _CHROMATIC.index(root)
        except ValueError:
            raise ValueError(f"Invalid root note: {root}")
        scale = [root]
        for step in _MAJOR_STEPS[:-1]:
            idx = (idx + step) % 12
            scale.append(_CHROMATIC[idx])
        return scale
