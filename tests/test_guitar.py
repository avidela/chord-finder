from implementations.guitar import StandardTuningFrettingService, FretSpanFilter


_service = StandardTuningFrettingService(
    playability_filters=[FretSpanFilter(max_span=5)]
)


def _fret_lists(fingerings):
    """Convert Fingering objects to plain list-of-fret-representations for assertions."""
    return [list(f.frets) for f in fingerings]


def test_c_major_open_chord():
    fingerings = _service.find_fingerings(["C", "E", "G"])
    assert ["x", 3, 2, 0, 1, 0] in _fret_lists(fingerings)


def test_g_major_open_chord():
    fingerings = _service.find_fingerings(["G", "B", "D"])
    assert [3, 2, 0, 0, 0, 3] in _fret_lists(fingerings)


def test_a_minor_open_chord():
    fingerings = _service.find_fingerings(["A", "C", "E"])
    assert ["x", 0, 2, 2, 1, 0] in _fret_lists(fingerings)


def test_a_minor_bar_chord():
    fingerings = _service.find_fingerings(["A", "C", "E"])
    assert [5, 7, 7, 5, 5, 5] in _fret_lists(fingerings)


def test_no_notes_returns_empty():
    assert _service.find_fingerings([]) == []


def test_single_note_returns_positions():
    fingerings = _service.find_fingerings(["E"])
    frets = _fret_lists(fingerings)
    assert ["x", "x", "x", "x", "x", 0] in frets
    assert ["x", 7, "x", "x", "x", "x"] in frets
