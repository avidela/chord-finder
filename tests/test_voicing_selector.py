"""Unit tests for VoicingScorer and BlockAnalyzer."""

from domain.voicings.block import BlockAnalyzer
from domain.voicings.scorer import VoicingScorer
from domain.voicings.strategies.fret_distance import FretDistanceStrategy


def _v(id_: int, frets: list) -> dict:
    return {"id": id_, "frets": frets}


class TestVoicingScorer:
    scorer = VoicingScorer()

    def test_same_frets_wins(self):
        """Identical voicings should score best."""
        prev = _v(-1, ["x", "x", 5, 5, 5, "x"])
        options = [
            _v(-10, ["x", 3, "x", 5, "x", "x"]),
            _v(-11, ["x", "x", 5, 5, 5, "x"]),  # identical to prev
            _v(-12, ["x", "x", "x", 5, 5, 3]),
        ]
        best = self.scorer.select_best(prev, prev, options)
        assert best == -11, f"Expected -11, got {best}"

    def test_c_d_shape_preferred_over_756(self):
        """C at 555 should prefer F D-shape 565 over 756."""
        prev = _v(-1, ["x", "x", 5, 5, 5, "x"])  # C major barre 555
        options = [
            _v(-136, ["x", "x", "x", 5, 6, 5]),  # D-shape
            _v(-156, ["x", "x", 7, 5, 6, "x"]),  # 756
        ]
        best = self.scorer.select_best(prev, prev, options)
        assert best == -136, f"Expected D-shape (-136), got {best}"

    def test_release_string_is_free(self):
        """Played→muted should cost 0 (just lift finger)."""
        prev = ["x", "x", 5, "x", "x", "x"]
        curr = ["x", "x", "x", "x", "x", "x"]
        dist = FretDistanceStrategy.dist(prev, curr)
        assert dist == 0, f"Expected 0, got {dist}"

    def test_add_string_costs_1(self):
        """Muted→played should cost 1 (place a finger)."""
        prev = ["x", "x", 5, "x", "x", "x"]
        curr = ["x", "x", 5, 6, "x", "x"]
        dist = FretDistanceStrategy.dist(prev, curr)
        assert dist == 1, f"Expected 1, got {dist}"

    def test_g_after_c_does_not_pick_open_strings(self):
        """G after C at 555 should pick a voicing near fret 5, not open 000."""
        c_555 = _v(-1, ["x", "x", 5, 5, 5, "x"])
        g_open = _v(-50, ["x", "x", 0, 0, 0, "x"])
        g_near_fret5 = _v(-52, [7, 5, 5, "x", "x", "x"])

        best = self.scorer.select_best(c_555, c_555, [g_open, g_near_fret5])
        assert best == -52, f"Expected nearby G at fret 5 (-52), got {best}"

    def test_fret_move_costs_distance(self):
        """Moving a finger costs the fret difference."""
        prev = [5, "x", "x", "x", "x", "x"]
        curr = [7, "x", "x", "x", "x", "x"]
        dist = FretDistanceStrategy.dist(prev, curr)
        assert dist == 2, f"Expected 2, got {dist}"

    def test_memory_bonus_prefers_previous(self):
        """Same voicing ID gets -30 memory bonus."""
        prev = _v(-1, [5, 5, 5, "x", "x", "x"])
        close = _v(-11, [6, 6, 6, "x", "x", "x"])
        far = _v(-12, [7, 6, 6, "x", "x", "x"])

        best_no_memory = self.scorer.select_best(prev, prev, [close, far])
        assert best_no_memory == -11, f"Expected close (-11), got {best_no_memory}"

        best_with_memory = self.scorer.select_best(
            prev, prev, [close, far], memory_voicing_id=-12
        )
        assert best_with_memory == -12, (
            f"Expected far with memory (-12), got {best_with_memory}"
        )

    def test_open_penalty_intimate(self):
        """Open strings above fret 2 penalised for intimate character."""
        prev = _v(-1, ["x", "x", 5, 5, 5, "x"])
        open_v = _v(-20, ["x", "x", "x", 0, 0, 0])
        closed = _v(-21, ["x", "x", 5, 5, 5, "x"])

        best = self.scorer.select_best(
            prev, prev, [open_v, closed], character="intimate"
        )
        assert best == -21, f"Expected closed (-21), got {best}"

    # ── Shape continuity ──────────────────────────────────────

    def test_shape_continuity_prefers_same_active_strings(self):
        """G after C→F→C should prefer D-shape (787) matching F's active
        strings {3,4,5}, even though (557) has lower fret distance from C."""
        # C(555): ['x','x',5,5,5,'x'] active={2,3,4}
        # F(565): ['x','x','x',5,6,5] active={3,4,5}
        # G options: (557)=['x',5,5,'x','x',7] active={1,2,5}
        #            (787)=['x','x','x',7,8,7] active={3,4,5}  ← matches F
        target = _v(-1, ["x", "x", 5, 5, 5, "x"])  # C(555)
        anchor = target
        # Without shape preference, (557) wins (distance 2 vs 6)
        close = _v(-20, ["x", 5, 5, "x", "x", 7])  # distance 2
        far_match = _v(-21, ["x", "x", "x", 7, 8, 7])  # distance 6, active={3,4,5}

        best_no_pref = self.scorer.select_best(target, anchor, [close, far_match])
        assert best_no_pref == -20, (
            f"Without shape pref, expected close (-20), got {best_no_pref}"
        )

        # With shape preference for {3,4,5}, far_match wins
        best_with_pref = self.scorer.select_best(
            target,
            anchor,
            [close, far_match],
            preferred_strings={3, 4, 5},
        )
        assert best_with_pref == -21, (
            f"With shape pref, expected far_match (-21), got {best_with_pref}"
        )

    def test_shape_continuity_partial_overlap_smaller_bonus(self):
        """Candidates overlapping by 2+ active strings get -10 bonus.
        When two candidates have the same fret distance and string count,
        the partial match wins with the -10 bonus."""
        target = _v(-1, ["x", "x", 5, 5, 5, "x"])
        anchor = target
        # Both candidates have same fret distance (4) AND same string count (2)
        # no_match: active={2,3}, zero overlap with pref={3,4,5} (only shares {3}=1)
        no_match = _v(-30, ["x", "x", 7, 7, "x", "x"])
        # partial: active={3,4}, shares 2 strings with pref={3,4,5}
        partial = _v(-31, ["x", "x", "x", 7, 7, "x"])

        # Without pref: same score → order wins
        best_no_pref = self.scorer.select_best(target, anchor, [no_match, partial])
        assert best_no_pref == -30, (
            f"Without pref, expected first (-30), got {best_no_pref}"
        )

        # With pref: partial gets -10 → wins
        best_with_pref = self.scorer.select_best(
            target,
            anchor,
            [no_match, partial],
            preferred_strings={3, 4, 5},
        )
        assert best_with_pref == -31, (
            f"With shape pref, expected partial (-31), got {best_with_pref}"
        )

    def test_shape_continuity_not_strong_enough_for_extreme_distance(self):
        """Even a -30 shape bonus can't overcome a massive fret distance
        gap — close_diff (dist=0) beats far_exact (dist=16) even with bonus."""
        target = _v(-1, ["x", "x", 5, 5, 5, "x"])
        anchor = target
        # active={3,4,5} but far in fret distance
        far_exact = _v(-40, ["x", "x", "x", 12, 13, 12])  # dist=16, score=96
        # active={2,3,4} but close (identical to target)
        close_diff = _v(-41, ["x", "x", 5, 5, 5, "x"])  # dist=0, score=0

        best_no_pref = self.scorer.select_best(target, anchor, [close_diff, far_exact])
        assert best_no_pref == -41, (
            f"Without pref, expected close_diff (-41), got {best_no_pref}"
        )

        best_with_pref = self.scorer.select_best(
            target,
            anchor,
            [close_diff, far_exact],
            preferred_strings={3, 4, 5},
        )
        # far_exact with bonus: 96 - 30 = 66 > 0, so close_diff still wins
        assert best_with_pref == -41, (
            f"Even with shape pref, close_diff should win, got {best_with_pref}"
        )

    def test_open_penalty_only_for_intimate_building(self):
        """Open strings only penalised for intimate/building, not open character."""
        prev = _v(-1, ["x", 5, 5, 5, 5, "x"])
        opted = _v(-20, ["x", "x", 5, 5, 5, "x"])
        opn_v = _v(-21, ["x", 0, 0, 0, 0, "x"])

        best = self.scorer.select_best(prev, prev, [opted, opn_v], character="intimate")
        assert best == -20, f"Expected closed (-20) for intimate, got {best}"

        best_open = self.scorer.select_best(
            prev, prev, [opted, opn_v], character="open"
        )
        assert best_open == -20, (
            f"Expected first option (-20) for open character, got {best_open}"
        )


class TestShapeReference:
    """Tests for VoicingSelector._find_shape_reference."""

    def test_no_block_returns_none(self):
        from domain.voicings.selector import VoicingSelector

        result = VoicingSelector._find_shape_reference([], None)
        assert result is None

    def test_no_non_anchor_shape_returns_none(self):
        from domain.voicings.selector import VoicingSelector

        # All chords use same active strings as anchor {2,3,4}
        anchor = ["x", "x", 5, 5, 5, "x"]
        block = [
            {"frets": ["x", "x", 5, 5, 5, "x"]},
            {"frets": ["x", "x", 3, 3, 3, "x"]},
        ]
        result = VoicingSelector._find_shape_reference(block, anchor)
        assert result is None

    def test_returns_most_recent_non_anchor_shape(self):
        from domain.voicings.selector import VoicingSelector

        anchor = ["x", "x", 5, 5, 5, "x"]  # active={2,3,4}
        block = [
            {"frets": ["x", "x", 5, 5, 5, "x"]},  # active={2,3,4} = anchor
            {"frets": ["x", "x", "x", 5, 6, 5]},  # active={3,4,5} ≠ anchor
            {"frets": ["x", "x", 5, 5, 5, "x"]},  # active={2,3,4} = anchor (repeat)
        ]
        result = VoicingSelector._find_shape_reference(block, anchor)
        assert result == {3, 4, 5}, f"Expected {{3,4,5}}, got {result}"


class TestBlockAnalyzer:
    blocks = BlockAnalyzer()

    def test_block_chords_finds_current_block(self):
        chords = [
            {"root": "C", "quality": "major"},
            {"type": "character_change", "character": "building"},
            {"root": "F", "quality": "major"},
            {"root": "G", "quality": "major"},
        ]
        result = self.blocks.block_chords(chords)
        assert len(result) == 2
        assert result[0]["root"] == "F"

    def test_block_character_defaults_to_intimate(self):
        assert self.blocks.block_character([]) == "intimate"

    def test_block_character_finds_latest(self):
        chords = [
            {"type": "character_change", "character": "building"},
            {"root": "C", "quality": "major"},
        ]
        assert self.blocks.block_character(chords) == "building"

    def test_find_block_start(self):
        chords = [
            {"root": "C"},
            {"type": "character_change"},
            {"root": "F"},
            {"root": "G"},
        ]
        assert self.blocks.find_block_start(chords, 3) == 2

    def test_find_block_end(self):
        chords = [
            {"root": "C"},
            {"type": "character_change"},
            {"root": "F"},
            {"root": "G"},
            {"type": "character_change"},
        ]
        assert self.blocks.find_block_end(chords, 2) == 3
