"""Unit tests for FingeringCalculator — finger assignment and validity."""

from typing import List, Union

from domain.fretboard.calculator import FingeringCalculator

_calc = FingeringCalculator()


def _fingers(frets: List[Union[int, str]]) -> List[Union[int, str]]:
    return _calc.calculate(frets)


def test_open_a_frets():
    assert _fingers(["x", 0, 2, 2, 2, 0]) == ["x", 0, 1, 1, 1, 0]


def test_barre_e_form():
    assert _fingers([5, 7, 7, 6, 5, 5]) == [1, 3, 3, 2, 1, 1]


def test_all_open():
    assert _fingers([0, 0, 0, 0, 0, 0]) == [0, 0, 0, 0, 0, 0]


def test_all_muted():
    assert _fingers(["x", "x", "x", "x", "x", "x"]) == ["x", "x", "x", "x", "x", "x"]


def test_more_than_4_positions_capped():
    assert _fingers([1, 2, 3, 4, 5, "x"]) == [1, 2, 3, 4, 4, "x"]


def test_adjacent_barre_valid():
    assert _calc.is_valid([5, 7, 7, 6, 5, 5], [1, 3, 3, 2, 1, 1]) is True


def test_non_contiguous_barre_blocked():
    assert _calc.is_valid([12, 12, 11, 9, 10, 12], [4, 4, 3, 1, 2, 4]) is False


def test_contiguous_with_open_or_muted_gap_valid():
    assert _calc.is_valid([5, 5, 0, 5, "x", 5], [1, 1, 0, 1, "x", 1]) is True


def test_same_finger_same_fret_intervening_valid():
    assert _calc.is_valid([5, 5, 5, 5, 5, 5], [1, 1, 1, 1, 1, 1]) is True


def test_single_string_always_valid():
    assert (
        _calc.is_valid(["x", "x", "x", "x", 5, "x"], ["x", "x", "x", "x", 1, "x"])
        is True
    )


def test_no_fretted_notes_valid():
    assert _calc.is_valid([0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]) is True


def test_full_barre_valid():
    assert _calc.is_valid([5, 5, 5, 5, 5, 5], [1, 1, 1, 1, 1, 1]) is True


def test_playable_partial_barre_730_valid():
    assert _calc.is_valid([9, 12, 11, 9, 10, 9], [1, 4, 3, 1, 2, 1]) is True


def test_barre_with_higher_fret_in_gap_valid():
    assert _calc.is_valid([2, 4, "x", 2, "x", "x"], [1, 2, "x", 1, "x", "x"]) is True


def test_barre_with_muted_string_in_gap_valid():
    assert _calc.is_valid([3, "x", 3, 3, "x", 3], [1, "x", 1, 1, "x", 1]) is True
