"""Unit tests for FingeringCalculator — finger assignment and validity."""

from typing import List, Union

from implementations.fingering_calculator import FingeringCalculator


_calc = FingeringCalculator()


def _fingers(frets: List[Union[int, str]]) -> List[Union[int, str]]:
    return _calc.calculate(frets)


# ── calculate() tests ───────────────────────────────────────────


def test_open_a_frets():
    """x02220 -> fingers should assign finger 1 to fret 2 on strings 3,4,5."""
    result = _fingers(["x", 0, 2, 2, 2, 0])
    assert result == ["x", 0, 1, 1, 1, 0]


def test_barre_e_form():
    """577655 (A barre at 5th) -> finger 1 barres fret 5, finger 2 on 6, finger 3 on 7."""
    result = _fingers([5, 7, 7, 6, 5, 5])
    # frets: 5,7,7,6,5,5  -> sorted unique: [5,6,7]
    # 5->1, 6->2, 7->3
    assert result == [1, 3, 3, 2, 1, 1]


def test_all_open():
    """All open -> no finger assignments."""
    result = _fingers([0, 0, 0, 0, 0, 0])
    assert result == [0, 0, 0, 0, 0, 0]


def test_all_muted():
    """All muted -> no finger assignments."""
    result = _fingers(["x", "x", "x", "x", "x", "x"])
    assert result == ["x", "x", "x", "x", "x", "x"]


def test_more_than_4_positions_capped():
    """5 unique fret positions -> fingers capped at 4."""
    result = _fingers([1, 2, 3, 4, 5, "x"])
    # unique: [1,2,3,4,5] -> 1->1, 2->2, 3->3, 4->4, 5->4
    assert result == [1, 2, 3, 4, 4, "x"]


# ── is_valid() tests ────────────────────────────────────────────


def test_adjacent_barre_valid():
    """Adjacent strings at same fret (E-form barre) -> valid."""
    frets = [5, 7, 7, 6, 5, 5]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is True


def test_non_contiguous_barre_blocked():
    """Finger 4 on strings 6,5,1 at fret 12 with finger 3 on string 4 at fret 11 in between -> invalid."""
    frets = [12, 12, 11, 9, 10, 12]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is False


def test_contiguous_with_open_or_muted_gap_valid():
    """Same finger on non-adjacent strings with open/muted string in between -> valid."""
    frets = [5, 5, 0, 5, "x", 5]
    fingers = _fingers(frets)
    # Fret 5 appears on 4 strings, but intervening strings are open or muted
    assert _calc.is_valid(frets, fingers) is True


def test_same_finger_same_fret_intervening_valid():
    """Same finger on non-adjacent strings but intervening string also at same fret -> valid (full barre)."""
    frets = [5, 5, 5, 5, 5, 5]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is True


def test_single_string_always_valid():
    """Single fretted string -> always valid (no barre)."""
    frets = ["x", "x", "x", "x", 5, "x"]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is True


def test_no_fretted_notes_valid():
    """All open or muted -> valid."""
    frets = [0, 0, 0, 0, 0, 0]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is True


def test_full_barre_across_all_strings_valid():
    """Full barre all 6 strings at same fret -> valid."""
    frets = [5, 5, 5, 5, 5, 5]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is True


def test_playable_partial_barre_730_valid():
    """Voicing 730: finger 1 on strings 6,3,1 at fret 9 with intervening strings 5,4,2 at different frets.
    
    This was confirmed by the user to be playable — finger 1 can curve to skip middle strings.
    """
    frets = [9, 12, 11, 9, 10, 9]
    fingers = _fingers(frets)
    assert _calc.is_valid(frets, fingers) is True


def test_barre_with_higher_fret_in_gap_valid():
    """Non-contiguous barre at fret 2 with intervening string at higher fret 4 -> valid (barre behind)."""
    frets = [2, 4, "x", 2, "x", "x"]
    fingers = _fingers(frets)
    # Finger 1 at fret 2, intervening string 5 at fret 4 (higher) -> fine
    assert _calc.is_valid(frets, fingers) is True


def test_barre_with_muted_string_in_gap_valid():
    """Non-contiguous barre but muted string in the gap -> valid (muted strings are skipped)."""
    frets = [3, "x", 3, 3, "x", 3]
    fingers = _fingers(frets)
    # Fret 3 on strings 6,4,3,1 with string 5 muted and string 2 muted
    # unique: [3] -> 3->1
    # finger 1 on strings 6,4,3,1 — but string 5 is muted (not checked), string 2 is muted
    # Actually string 5 is 'x' which is filtered out from the check
    # String indices with finger 1: 0, 2, 3, 5
    # Gap between 0 and 2: string 1 is 'x' (fingers[1] = 'x', not a positive int) -> fine
    # Gap between 2 and 3: adjacent -> fine
    # Gap between 3 and 5: string 4 is 'x' -> fine
    assert _calc.is_valid(frets, fingers) is True
