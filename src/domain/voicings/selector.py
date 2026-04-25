"""Selects the best voicing to minimise hand movement."""

from __future__ import annotations

from typing import Any, List, Optional, Union

from domain.voicings.models import ChordVoicing, VoicingRef

# Character bias configuration (mirrors frontend's CHARACTER_BIAS)
_CHARACTER_BIAS: dict[str, dict[str, int]] = {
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


class VoicingSelector:
    """Scores voicings by per-string fret distance, character bias, and memory."""

    @staticmethod
    def _frets_list(
        v: Union["ChordVoicing", VoicingRef, dict],
    ) -> List[Union[int, str]]:
        if isinstance(v, dict):
            return v.get("frets", v.get("voicing_frets", []))
        return list(v.frets)

    @staticmethod
    def _fret_distance(a: List[Union[int, str]], b: List[Union[int, str]]) -> int:
        """Sum of absolute fret differences per string.
        - Plucking a new string costs +1 (just place a finger).
        - Releasing a string costs 0 (just lift a finger).
        This matches the physical reality: releasing is free,
        adding requires a small placement.
        """
        dist = 0
        for i in range(6):
            af = a[i] if i < len(a) else "x"
            bf = b[i] if i < len(b) else "x"
            a_on = af != "x"
            b_on = bf != "x"
            if a_on and b_on:
                dist += abs(int(af) - int(bf))
            elif not a_on and b_on:
                dist += 1  # muted -> played: place a finger
            # played -> muted: free (just lift)
        return dist

    @staticmethod
    def _metrics(frets: List[Union[int, str]]) -> dict[str, Any]:
        strings = 0
        min_fret = 99
        max_fret = 0
        has_open = False
        for f in frets:
            if f == "x":
                continue
            strings += 1
            v = int(f)
            if v > 0:
                if v < min_fret:
                    min_fret = v
                if v > max_fret:
                    max_fret = v
            else:
                has_open = True
                min_fret = 0
        return {
            "handCenter": 0
            if has_open
            else ((min_fret + max_fret) / 2 if strings > 0 else 0),
            "strings": strings,
            "isOpen": has_open and strings > 0,
        }

    def select_best(
        self,
        target: Union["ChordVoicing", VoicingRef, dict],
        anchor: Union["ChordVoicing", VoicingRef, dict],
        options: List[Union["ChordVoicing", VoicingRef, dict]],
        character: str = "intimate",
        memory_voicing_id: Optional[int] = None,
    ) -> int:
        target_frets = self._frets_list(target)
        anchor_frets = self._frets_list(anchor)
        target_metrics = self._metrics(target_frets)
        bias = _CHARACTER_BIAS.get(character, _CHARACTER_BIAS["intimate"])

        best_id: Optional[int] = None
        low_score = float("inf")

        for voicing in options:
            cur_frets = self._frets_list(voicing)
            cur_metrics = self._metrics(cur_frets)

            # Per-string fret distance (replaces old handCenter)
            local = self._fret_distance(target_frets, cur_frets) * 4
            global_ = self._fret_distance(anchor_frets, cur_frets) * 2
            style = abs(target_metrics["strings"] - cur_metrics["strings"]) * 1.5

            # Character-based penalties
            open_penalty = bias["open_penalty"] if cur_metrics["isOpen"] else 0
            low_fret_penalty = (
                bias["low_fret_penalty"] if 0 < cur_metrics["handCenter"] < 4 else 0
            )
            string_penalty = (
                10
                if cur_metrics["strings"] < bias["min_strings"]
                or cur_metrics["strings"] > bias["max_strings"]
                else 0
            )

            # Memory bonus
            vid = voicing.id if hasattr(voicing, "id") else voicing.get("id", 0)
            memory_bonus = (
                -30 if memory_voicing_id is not None and vid == memory_voicing_id else 0
            )

            total = (
                local
                + global_
                + style
                + open_penalty
                + low_fret_penalty
                + string_penalty
                + memory_bonus
            )
            if total < low_score:
                low_score = total
                best_id = vid if hasattr(voicing, "id") else voicing.get("id", 0)

        if best_id is None:
            best_id = (
                options[0].id if hasattr(options[0], "id") else options[0].get("id", 0)
            )
        return best_id
