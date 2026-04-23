import pytest
from chords import InvalidChordError, get_notes_for_chord


def test_get_notes_for_c_major():
    """Tests that a C major chord returns the correct notes."""
    assert get_notes_for_chord("C") == ["C", "E", "G"]


def test_get_notes_for_a_minor():
    """Tests that an A minor chord returns the correct notes."""
    assert get_notes_for_chord("Am") == ["A", "C", "E"]


def test_get_notes_for_g_major_seventh():
    """Tests that a G major seventh chord returns the correct notes."""
    assert get_notes_for_chord("Gmaj7") == ["G", "B", "D", "F#"]


def test_get_notes_for_f_sharp_minor():
    """Tests that a F sharp minor chord returns the correct notes."""
    assert get_notes_for_chord("F#m") == ["F#", "A", "C#"]


def test_invalid_chord_name_raises_error():
    """Tests that an invalid chord name raises InvalidChordError."""
    with pytest.raises(InvalidChordError):
        get_notes_for_chord("InvalidChord")


def test_empty_chord_name_raises_error():
    """Tests that an empty string raises InvalidChordError."""
    with pytest.raises(InvalidChordError):
        get_notes_for_chord("")
