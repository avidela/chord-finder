from guitar import find_chord_fingerings


def test_find_fingerings_for_c_major():
    """Tests that the common C major open chord is found."""
    notes = ["C", "E", "G"]
    fingerings = find_chord_fingerings(notes)

    # Standard C major: x32010
    c_major_open_chord = ["x", 3, 2, 0, 1, 0]

    assert (
        c_major_open_chord in fingerings
    ), "The standard C major open chord was not found."


def test_find_fingerings_for_g_major():
    """Tests that the common G major open chord is found."""
    notes = ["G", "B", "D"]
    fingerings = find_chord_fingerings(notes)

    # Standard G major: 320003
    g_major_open_chord = [3, 2, 0, 0, 0, 3]

    assert (
        g_major_open_chord in fingerings
    ), "The standard G major open chord was not found."


def test_find_fingerings_for_a_minor():
    """Tests that the common A minor open chord is found."""
    notes = ["A", "C", "E"]
    fingerings = find_chord_fingerings(notes)

    # Standard Am open chord: x02210
    a_minor_open_chord = ["x", 0, 2, 2, 1, 0]

    assert (
        a_minor_open_chord in fingerings
    ), "The standard A minor open chord was not found."


def test_find_bar_chord_a_minor():
    """Tests that the A minor bar chord at the 5th fret is found."""
    notes = ["A", "C", "E"]
    fingerings = find_chord_fingerings(notes)

    # Am bar chord: 577555
    a_minor_bar_chord = [5, 7, 7, 5, 5, 5]

    assert (
        a_minor_bar_chord in fingerings
    ), "The A minor bar chord at the 5th fret was not found."


def test_no_notes_returns_empty_list():
    """Tests that providing no notes results in an empty list of fingerings."""
    assert find_chord_fingerings([]) == []


def test_single_note_returns_positions():
    """Tests that a single note returns all its positions."""
    fingerings = find_chord_fingerings(["E"])
    # Should contain the open E string position
    assert ["x", "x", "x", "x", "x", 0] in fingerings
    # And the open A string, 7th fret position
    assert ["x", 7, "x", "x", "x", "x"] in fingerings
