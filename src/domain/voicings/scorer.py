"""Voicing scoring — fret distance, metrics, and bias-based selection."""

from typing import Any, Union

from domain.voicings.models import ChordVoicing

# Character bias configuration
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

PickContext = dict[str, Any]


class VoicingScorer:
    """Scores voicings by per-string fret distance, character bias, and memory."""

    @staticmethod
    def _frets_list(v: PickContext | ChordVoicing) -> list[Union[int, str]]:
        if isinstance(v, dict):
            return v.get("frets", v.get("voicing_frets", []))
        return list(v.frets)

    @staticmethod
    def fret_distance(a: list[Union[int, str]], b: list[Union[int, str]]) -> int:
        """Per-string distance. Release=0, add=1, move=fret diff."""
        dist = 0
        for i in range(6):
            af = a[i] if i < len(a) else "x"
            bf = b[i] if i < len(b) else "x"
            a_on, b_on = af != "x", bf != "x"
            if a_on and b_on:
                dist += abs(int(af) - int(bf))
            elif not a_on and b_on:
                dist += 1
        return dist

    @staticmethod
    def metrics(frets: list[Union[int, str]]) -> dict[str, Any]:
        strings = 0
        min_fret, max_fret = 99, 0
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
        hc = 0 if has_open else ((min_fret + max_fret) / 2 if strings > 0 else 0)
        return {
            "handCenter": hc,
            "strings": strings,
            "isOpen": has_open and strings > 0,
        }

    @staticmethod
    def filter_voicings(
        voicings: list[ChordVoicing],
        fret_min: int | None = None,
        fret_max: int | None = None,
        min_strings: int = 0,
        max_strings: int = 6,
    ) -> list[ChordVoicing]:
        """Apply fret range and string count filters."""
        filtered = []
        for v in voicings:
            frets = list(v.frets)
            frets_int = [-1 if f == "x" else int(f) for f in frets]
            fretted = [f for f in frets_int if f > 0]
            sc = sum(1 for f in frets_int if f >= 0)
            if fret_min is not None and fretted and min(fretted) < fret_min:
                continue
            if fret_max is not None and fretted and max(fretted) > fret_max:
                continue
            if sc < min_strings or sc > max_strings:
                continue
            filtered.append(v)
        return filtered

    def select_best(
        self,
        target: PickContext | ChordVoicing,
        anchor: PickContext | ChordVoicing,
        options: list[PickContext | ChordVoicing],
        character: str = "intimate",
        memory_voicing_id: int | None = None,
    ) -> int:
        target_frets = self._frets_list(target)
        anchor_frets = self._frets_list(anchor)
        target_metrics = self.metrics(target_frets)
        bias = _CHARACTER_BIAS.get(character, _CHARACTER_BIAS["intimate"])

        best_id: int | None = None
        low_score = float("inf")

        for voicing in options:
            cur_frets = self._frets_list(voicing)
            cur_metrics = self.metrics(cur_frets)

            local = self.fret_distance(target_frets, cur_frets) * 4
            global_ = self.fret_distance(anchor_frets, cur_frets) * 2
            style = abs(target_metrics["strings"] - cur_metrics["strings"]) * 1.5

            v_id = voicing.id if hasattr(voicing, "id") else voicing.get("id", 0)
            open_penalty = bias["open_penalty"] if cur_metrics["isOpen"] else 0
            low_penalty = (
                bias["low_fret_penalty"] if 0 < cur_metrics["handCenter"] < 4 else 0
            )
            str_penalty = (
                10
                if cur_metrics["strings"] < bias["min_strings"]
                or cur_metrics["strings"] > bias["max_strings"]
                else 0
            )
            mem_bonus = (
                -30
                if memory_voicing_id is not None and v_id == memory_voicing_id
                else 0
            )

            total = (
                local
                + global_
                + style
                + open_penalty
                + low_penalty
                + str_penalty
                + mem_bonus
            )
            if total < low_score:
                low_score = total
                best_id = v_id

        if best_id is None:
            best_id = (
                options[0].id if hasattr(options[0], "id") else options[0].get("id", 0)
            )
        return best_id
