"""Selects the best voicing to minimise hand movement."""

from __future__ import annotations

from typing import List, Optional, Union

from domain.voicings.characteristics import VoicingCharacteristicsCalculator
from domain.voicings.models import ChordVoicing, VoicingRef


class VoicingSelector:
    """Scores voicings by proximity to target and anchor chords."""

    def __init__(self, characteristics_calculator: VoicingCharacteristicsCalculator):
        self._calc = characteristics_calculator

    def select_best(
        self,
        target: Union["ChordVoicing", VoicingRef],
        anchor: Union["ChordVoicing", VoicingRef],
        options: List[Union["ChordVoicing", VoicingRef]],
    ) -> int:
        target_chars = self._calc.calculate(target.frets)
        anchor_chars = self._calc.calculate(anchor.frets)

        best_id: Optional[int] = None
        low_score = float("inf")

        for voicing in options:
            cur = self._calc.calculate(voicing.frets)
            local_diff = abs(target_chars["handCenter"] - cur["handCenter"]) * 4
            global_diff = abs(anchor_chars["handCenter"] - cur["handCenter"]) * 2
            style_diff = abs(target_chars["strings"] - cur["strings"]) * 1.5
            open_penalty = (
                20 if (anchor_chars["handCenter"] > 2 and cur["isOpen"]) else 0
            )
            total = local_diff + global_diff + style_diff + open_penalty

            if total < low_score:
                low_score = total
                best_id = voicing.id

        return best_id if best_id is not None else options[0].id
