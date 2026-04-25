"""Musical insights for a chord voicing — notes, inversion, CAGED shape."""

from typing import List, Union

from domain.fretboard.models import Fretboard

_fretboard = Fretboard()

# Map chord quality to intervals from root
_QUALITY_INTERVALS: dict[str, list[int]] = {
    "major": [0, 4, 7],
    "minor": [0, 3, 7],
    "7": [0, 4, 7, 10],
    "maj7": [0, 4, 7, 11],
    "min7": [0, 3, 7, 10],
    "sus2": [0, 2, 7],
    "sus4": [0, 5, 7],
    "5": [0, 7],
    "dim": [0, 3, 6],
    "dim7": [0, 3, 6, 9],
}

_INTERVAL_NAMES = {
    0: "Root",
    1: "b2",
    2: "2",
    3: "b3",
    4: "3",
    5: "4",
    6: "b5",
    7: "5",
    8: "b6",
    9: "6",
    10: "b7",
    11: "7",
}

# CAGED templates — frets are ints (>0) for fretted or -1 for muted/x
# Normalised so lowest fretted string is at fret 1
_CAGED_TEMPLATES: dict[str, list[int]] = {
    "C": [-1, 3, 2, 0, 1, 0],
    "A": [-1, 0, 2, 2, 2, 0],
    "G": [3, 2, 0, 0, 0, 3],
    "E": [0, 2, 2, 1, 0, 0],
    "D": [-1, -1, 0, 2, 3, 2],
}


def _detect_caged_shape(frets: List[Union[int, str]]) -> str | None:
    """Detect CAGED shape for a major chord voicing.

    Normalises the voicing by subtracting the lowest fret, then compares
    against the five CAGED templates. Returns the shape letter or None.
    """
    # Convert strings to ints (-1 for muted)
    frets_int: list[int] = []
    for f in frets:
        if isinstance(f, str) and f == "x":
            frets_int.append(-1)
        else:
            frets_int.append(int(f))

    # Find lowest fretted fret
    fretted = [f for f in frets_int if f >= 0]
    if not fretted:
        return None

    lowest = min(fretted)

    # Normalise: shift so lowest fret = 0
    norm = [f - lowest if f >= 0 else -1 for f in frets_int]

    # Check each template
    for shape, tmpl in _CAGED_TEMPLATES.items():
        # A match: every non-muted position in either pattern must agree on the
        # difference between the two patterns.
        ok = True
        for n, t in zip(norm, tmpl, strict=False):
            if n == -1 and t == -1:
                continue  # both muted → ok
            if n == -1 or t == -1:
                ok = False  # one muted, one not → no match
                break
            if n != t:
                ok = False
                break
        if ok:
            return shape

    return None


def compute_insights(
    chord_root: str,
    quality: str,
    frets: List[Union[int, str]],
) -> dict:
    """Return musical insights for a voicing.

    Returns:
        notes_played: list of note names being sounded
        bass_note: lowest sounding note
        bass_function: interval of the bass (root/3rd/5th/passing)
        bass_interval: name of the bass interval from root
        string_count: number of non-muted strings
        mute_pattern: which strings are muted (e.g. 'x30210')
        caged: CAGED shape letter if recognised, None otherwise
    """
    intervals = _QUALITY_INTERVALS.get(quality, [0, 4, 7])
    root_index = _fretboard.NOTES.index(chord_root)

    # Map fret positions to actual note names
    notes_played: list[str] = []
    lowest_note: str | None = None
    lowest_fret = 99

    mute_chars: list[str] = []

    for string_idx in range(6):
        fret = frets[string_idx]
        if fret == "x":
            mute_chars.append("x")
            continue
        mute_chars.append(str(fret))
        note = _fretboard.get_note(6 - string_idx, int(fret))
        notes_played.append(note)

        if isinstance(fret, int) and fret > 0 and fret < lowest_fret:
            lowest_fret = fret
            lowest_note = note
        elif (
            isinstance(fret, int)
            and fret == 0
            and lowest_fret == 99
            and lowest_note is None
        ):
            lowest_note = note

    # Determine bass interval
    bass_interval_name = None
    if lowest_note:
        lowest_idx = _fretboard.NOTES.index(lowest_note)
        semitones = (lowest_idx - root_index) % 12
        if semitones in intervals:
            position = intervals.index(semitones)
            ordinal = {0: "root", 1: "3rd", 2: "5th", 3: "7th"}.get(
                position, f"alt{position}"
            )
        else:
            ordinal = "passing"
        bass_interval_name = _INTERVAL_NAMES.get(semitones, f"b{semitones}")
    else:
        ordinal = None

    # CAGED shape
    caged = _detect_caged_shape(list(frets)) if quality == "major" else None

    return {
        "notes_played": notes_played,
        "bass_note": lowest_note,
        "bass_function": ordinal,
        "bass_interval": bass_interval_name,
        "string_count": len(notes_played),
        "mute_pattern": "".join(mute_chars),
        "caged": caged,
    }
