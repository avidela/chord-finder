"""Unit tests for VoicingScorer and BlockAnalyzer."""

from domain.voicings.block import BlockAnalyzer
from domain.voicings.scorer import VoicingScorer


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
        dist = self.scorer.fret_distance(prev, curr)
        assert dist == 0, f"Expected 0, got {dist}"

    def test_add_string_costs_1(self):
        """Muted→played should cost 1 (place a finger)."""
        prev = ["x", "x", 5, "x", "x", "x"]
        curr = ["x", "x", 5, 6, "x", "x"]
        dist = self.scorer.fret_distance(prev, curr)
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
        dist = self.scorer.fret_distance(prev, curr)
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
