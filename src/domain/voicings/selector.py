"""High-level voicing selection — orchestrates block analysis and scoring."""

from domain.voicings.block import BlockAnalyzer
from domain.voicings.models import ChordVoicing
from domain.voicings.scorer import VoicingScorer

PickContext = dict  # { frets, root, quality, type?, character? }


class VoicingSelector:
    """Orchestrates block analysis and scoring."""

    def __init__(self) -> None:
        self.blocks = BlockAnalyzer()
        self.scorer = VoicingScorer()

    def pick(
        self,
        root: str,
        quality: str,
        previous_chords: list[PickContext],
        character: str | None = None,
        filters: dict | None = None,
    ) -> dict:
        """Look up voicings, apply filters, score, return best."""
        options = ChordVoicing.query.filter_by(root=root, quality=quality).all()
        if not options:
            return {"best_index": 0, "best_id": None}

        f = filters or {}
        filtered = self.scorer.filter_voicings(
            options,
            fret_min=f.get("fretMin"),
            fret_max=f.get("fretMax"),
            min_strings=f.get("minStrings", 0),
            max_strings=f.get("maxStrings", 6),
        )
        if not filtered:
            filtered = options[:5]

        char = character or self.blocks.block_character(previous_chords)
        block = self.blocks.block_chords(previous_chords)

        option_dicts = [
            {
                "id": v.id,
                "name": v.name,
                "frets": list(v.frets),
                "fingers": list(v.fingers),
                "insights": v.insights,
            }
            for v in filtered
        ]

        if block:
            last = block[-1]
            anchor = block[0]
        else:
            fallback = self.blocks.last_playable(previous_chords)
            if not fallback:
                return {"best_index": 0, "best_id": option_dicts[0]["id"]}
            last = anchor = fallback

        prev_frets = last.get("frets", last.get("voicing_frets", []))
        anchor_frets = anchor.get("frets", anchor.get("voicing_frets", []))

        memory_id = self._find_memory_id(block, last)
        preferred = self._find_shape_reference(block, anchor_frets)

        best_id = self.scorer.select_best(
            {"frets": prev_frets, "id": -1},
            {"frets": anchor_frets, "id": -2},
            option_dicts,
            character=char,
            memory_voicing_id=memory_id,
            preferred_strings=preferred,
        )
        best_index = next(
            (i for i, v in enumerate(option_dicts) if v.get("id") == best_id),
            0,
        )
        return {"best_index": best_index, "best_id": best_id, "voicings": option_dicts}

    def recalc(
        self,
        chords: list[dict],
        from_idx: int = 0,
        character: str = "intimate",
    ) -> list[int]:
        """Recalculate voice leading for a list of chord dicts."""
        if len(chords) < 2:
            return []

        result: list[int] = []
        block_start = self.blocks.find_block_start(chords, from_idx)
        block_end = self.blocks.find_block_end(chords, block_start)

        while block_start < len(chords):
            blk = [
                c
                for c in chords[block_start : block_end + 1]
                if c.get("type") not in ("break", "character_change")
            ]

            if len(blk) >= 2:
                result.extend(self._score_block(blk, chords, from_idx, character))
            else:
                for c in blk:
                    if chords.index(c) >= from_idx:
                        result.append(0)

            block_start = block_end + 1
            if block_start < len(chords):
                block_end = self.blocks.find_block_end(chords, block_start)

        return result

    # ── Private helpers ─────────────────────────────────────────

    @staticmethod
    def _find_shape_reference(
        block: list[PickContext], anchor_frets: list | None
    ) -> set[int] | None:
        """Find the preferred active string set from the most recent chord
        in the block whose active strings differ from the anchor."""
        if not block:
            return None
        anchor_active = {i for i, f in enumerate(anchor_frets or []) if str(f) != "x"}
        if not anchor_active:
            return None
        for c in reversed(block):
            frets = c.get("frets", c.get("voicing_frets", []))
            active = {i for i, f in enumerate(frets) if str(f) != "x"}
            if active and active != anchor_active:
                return active
        return None

    def _find_memory_id(
        self, block: list[PickContext], last: PickContext
    ) -> int | None:
        last_key = f"{last.get('root', '')}|{last.get('quality', '')}"
        for c in reversed(block[:-1]):
            if f"{c.get('root', '')}|{c.get('quality', '')}" == last_key:
                sel_idx = c.get("selIdx", c.get("sel_idx"))
                if sel_idx is not None and c.get("voicings"):
                    return c["voicings"][sel_idx].get("id")
                elif sel_idx is not None:
                    return sel_idx
        return None

    def _score_block(
        self,
        blk: list[dict],
        chords: list[dict],
        from_idx: int,
        character: str,
    ) -> list[int]:
        anchor_frets = blk[0].get("frets", [])
        preferred = self._find_shape_reference(blk, anchor_frets)
        prev_frets = anchor_frets
        result: list[int] = []

        for c in blk:
            ci = chords.index(c)
            if ci < from_idx:
                prev_frets = c.get("frets", [])
                continue

            voicings = c.get("voicings", [])
            if not voicings:
                result.append(0)
                continue

            memory_id = self._find_memory_in_block(blk, c, chords)
            best_id = self.scorer.select_best(
                {"frets": prev_frets, "id": -1},
                {"frets": anchor_frets, "id": -2},
                voicings,
                character=character,
                memory_voicing_id=memory_id,
                preferred_strings=preferred,
            )
            idx = next((i for i, v in enumerate(voicings) if v.get("id") == best_id), 0)
            result.append(idx)
            prev_frets = c.get("frets", voicings[idx].get("frets", []))

        return result

    def _find_memory_in_block(
        self,
        blk: list[dict],
        current: dict,
        chords: list[dict],
    ) -> int | None:
        ci = chords.index(current)
        chord_key = f"{current.get('root', '')}|{current.get('quality', '')}"
        for p in blk:
            pi = chords.index(p)
            if pi < ci and f"{p.get('root', '')}|{p.get('quality', '')}" == chord_key:
                sel_idx = p.get("selIdx", p.get("sel_idx", 0))
                if sel_idx is not None and p.get("voicings"):
                    return p["voicings"][sel_idx].get("id")
        return None
