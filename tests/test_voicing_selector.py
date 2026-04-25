"""Unit tests for VoicingSelector — voice leading scoring."""

from domain.voicings.selector import VoicingSelector


def _v(id_: int, frets: list) -> dict:
    return {"id": id_, "frets": frets}


class TestVoicingSelector:
    selector = VoicingSelector()

    def test_same_frets_wins(self):
        """Identical voicings should score best."""
        prev = _v(-1, ["x", "x", 5, 5, 5, "x"])
        options = [
            _v(-10, ["x", 3, "x", 5, "x", "x"]),
            _v(-11, ["x", "x", 5, 5, 5, "x"]),  # identical to prev
            _v(-12, ["x", "x", "x", 5, 5, 3]),
        ]
        best = self.selector.select_best(prev, prev, options)
        assert best == -11, f"Expected -11, got {best}"

    def test_c_d_shape_preferred_over_756(self):
        """C at 555 should prefer F D-shape 565 over 756."""
        prev = _v(-1, ["x", "x", 5, 5, 5, "x"])  # C major barre 555
        options = [
            _v(-136, ["x", "x", "x", 5, 6, 5]),  # D-shape
            _v(-156, ["x", "x", 7, 5, 6, "x"]),  # 756
        ]
        best = self.selector.select_best(prev, prev, options)
        assert best == -136, f"Expected D-shape (-136), got {best}"

    def test_release_string_is_free(self):
        """Played->muted should cost 0 (just lift finger)."""
        prev = ["x", "x", 5, "x", "x", "x"]
        curr = ["x", "x", "x", "x", "x", "x"]
        dist = self.selector._fret_distance(prev, curr)
        assert dist == 0, f"Expected 0, got {dist}"

    def test_add_string_costs_1(self):
        """Muted->played should cost 1 (place a finger)."""
        prev = ["x", "x", 5, "x", "x", "x"]
        curr = ["x", "x", 5, 6, "x", "x"]
        dist = self.selector._fret_distance(prev, curr)
        # String 3: 5->5 diff=0, String 4: x->6 cost=1
        assert dist == 1, f"Expected 1, got {dist}"

    def test_g_after_c_does_not_pick_open_strings(self):
        """G after C at 555 should pick a voicing near fret 5, not open 000."""
        c_555 = _v(-1, ["x", "x", 5, 5, 5, "x"])
        g_open = _v(-50, ["x", "x", 0, 0, 0, "x"])  # D,G,B at 0
        g_near_fret5 = _v(-52, [7, 5, 5, "x", "x", "x"])  # B,D,G at fret 5 area

        best = self.selector.select_best(c_555, c_555, [g_open, g_near_fret5])
        assert best == -52, f"Expected nearby G at fret 5 (-52), got {best}"

    def test_fret_move_costs_distance(self):
        """Moving a finger costs the fret difference."""
        prev = [5, "x", "x", "x", "x", "x"]
        curr = [7, "x", "x", "x", "x", "x"]
        dist = self.selector._fret_distance(prev, curr)
        assert dist == 2, f"Expected 2, got {dist}"

    def test_memory_bonus_prefers_previous(self):
        """Same voicing ID gets -30 memory bonus."""
        prev = _v(-1, [5, 5, 5, "x", "x", "x"])
        # Distance from [5,5,5,x,x,x]:
        #   [6,6,6,x,x,x] = 3 frets diff
        #   [x,10,10,x,x,x] = released string=0, 10-5+10-5=10
        close = _v(-11, [6, 6, 6, "x", "x", "x"])  # dist=3, score=18
        far = _v(-12, [7, 6, 6, "x", "x", "x"])  # dist=4, score=24

        # Without memory, close wins (18 < 24)
        best_no_memory = self.selector.select_best(prev, prev, [close, far])
        assert best_no_memory == -11, f"Expected close (-11), got {best_no_memory}"

        # With memory on far: 24-30=-6 < 18, so far wins
        best_with_memory = self.selector.select_best(
            prev, prev, [close, far], memory_voicing_id=-12
        )
        assert best_with_memory == -12, (
            f"Expected far with memory (-12), got {best_with_memory}"
        )

    def test_open_penalty_intimate(self):
        """Open strings above fret 2 penalised for intimate character."""
        prev = _v(-1, ["x", "x", 5, 5, 5, "x"])
        open_v = _v(-20, ["x", "x", "x", 0, 0, 0])
        closed = _v(-21, ["x", "x", 5, 5, 5, "x"])  # identical

        best = self.selector.select_best(
            prev, prev, [open_v, closed], character="intimate"
        )
        assert best == -21, f"Expected closed (-21), got {best}"

    def test_open_penalty_only_for_intimate_building(self):
        """Open strings only penalised for intimate/building, not open character."""
        # Use a prev at fret 5 with 4 strings
        prev = _v(-1, ["x", 5, 5, 5, 5, "x"])
        # Both options have same fret distance
        opted = _v(-20, ["x", "x", 5, 5, 5, "x"])  # closed
        opn_v = _v(-21, ["x", 0, 0, 0, 0, "x"])  # open

        # intimate: open_penalty=30 so closed wins
        best = self.selector.select_best(
            prev, prev, [opted, opn_v], character="intimate"
        )
        assert best == -20, f"Expected closed (-20) for intimate, got {best}"

        # open: no penalty, both have same fret distance so first option wins
        best_open = self.selector.select_best(
            prev, prev, [opted, opn_v], character="open"
        )
        assert best_open == -20, (
            f"Expected first option (-20) for open character, got {best_open}"
        )
