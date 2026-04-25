"""Bias penalties for character (intimate, building, open)."""

from domain.voicings.strategies import CandidateVoicing, ScoringStrategy

_BIAS: dict[str, dict[str, int]] = {
    "intimate": {
        "min_strings": 3,
        "max_strings": 4,
        "open_penalty": 30,
        "low_fret_penalty": 15,
    },
    "building": {
        "min_strings": 3,
        "max_strings": 5,
        "open_penalty": 20,
        "low_fret_penalty": 8,
    },
    "open": {
        "min_strings": 0,
        "max_strings": 6,
        "open_penalty": 0,
        "low_fret_penalty": 0,
    },
}


class CharacterBiasStrategy(ScoringStrategy):
    """Apply open-string penalty, low-fret penalty, and string-count range
    penalty based on the block's character."""

    def score(
        self,
        target_frets: list,
        anchor_frets: list,
        candidate: CandidateVoicing,
        context: dict,
    ) -> float:
        bias = _BIAS.get(context.get("character", "intimate"), _BIAS["intimate"])
        frets = candidate.frets

        has_open = any(str(f) == "0" for f in frets)
        played = [int(f) for f in frets if str(f) not in ("x", "0")]
        min_fret = min(played) if played else 99
        max_fret = max(played) if played else 0
        center = 0 if has_open else ((min_fret + max_fret) / 2 if played else 0)
        strings = sum(1 for f in frets if str(f) != "x")

        total = 0.0
        if has_open:
            total += bias["open_penalty"]
        if 0 < center < 4:
            total += bias["low_fret_penalty"]
        if strings < bias["min_strings"] or strings > bias["max_strings"]:
            total += 10
        return total
