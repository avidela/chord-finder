"""Character block boundary detection."""

from typing import Any

PickContext = dict[str, Any]  # { frets, root, quality, type?, character? }


class BlockAnalyzer:
    """Finds character blocks and their boundaries."""

    @staticmethod
    def block_chords(previous_chords: list[PickContext]) -> list[PickContext]:
        """Extract chords in the current character block."""
        block = []
        for c in reversed(previous_chords):
            if c.get("type") == "character_change":
                break
            if c.get("type") == "break":
                continue
            block.insert(0, c)
        return block

    @staticmethod
    def block_character(previous_chords: list[PickContext]) -> str:
        for c in reversed(previous_chords):
            if c.get("type") == "character_change" and c.get("character"):
                return c["character"]
        return "intimate"

    @staticmethod
    def last_playable(previous_chords: list[PickContext]) -> PickContext | None:
        for c in reversed(previous_chords):
            if c.get("frets") or c.get("voicing_frets"):
                return c
        return None

    @staticmethod
    def find_block_start(chords: list[dict], from_idx: int) -> int:
        start = from_idx
        while start > 0 and chords[start - 1].get("type") != "character_change":
            start -= 1
        return start

    @staticmethod
    def find_block_end(chords: list[dict], start_idx: int) -> int:
        end = start_idx
        while (
            end + 1 < len(chords) and chords[end + 1].get("type") != "character_change"
        ):
            end += 1
        return end
