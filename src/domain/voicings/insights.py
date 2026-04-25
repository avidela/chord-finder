"""Musical insights for a chord voicing — notes played, inversion, bass note."""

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

_STRING_LABELS = ["E", "A", "D", "G", "B", "e"]


def compute_insights(
    chord_root: str,
    quality: str,
    frets: List[Union[int, str]],
) -> dict:
    """Return musical insights for a voicing.

    Returns:
        notes_played: list of note names being sounded
        bass_note: lowest sounding note
        bass_interval: interval of the bass note from root
        string_count: number of non-muted strings
        mute_pattern: which strings are muted (e.g. 'x30210')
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

    return {
        "notes_played": notes_played,
        "bass_note": lowest_note,
        "bass_function": ordinal,
        "bass_interval": bass_interval_name,
        "string_count": len(notes_played),
        "mute_pattern": "".join(mute_chars),
    }
