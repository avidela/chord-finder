import pytest
from implementations.chords import PyChordChordService


_service = PyChordChordService()


def test_c_major_notes():
    assert _service.get_notes("C") == ["C", "E", "G"]


def test_a_minor_notes():
    assert _service.get_notes("Am") == ["A", "C", "E"]


def test_g_major_seventh_notes():
    assert _service.get_notes("Gmaj7") == ["G", "B", "D", "F#"]


def test_f_sharp_minor_notes():
    assert _service.get_notes("F#m") == ["F#", "A", "C#"]


def test_invalid_chord_raises_value_error():
    with pytest.raises(ValueError):
        _service.get_notes("InvalidChord")


def test_empty_chord_raises_value_error():
    with pytest.raises(ValueError):
        _service.get_notes("")
