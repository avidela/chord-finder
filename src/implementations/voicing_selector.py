from typing import List, Union, Optional

from domain_models import ChordVoicing
from implementations.voicing_ref import VoicingRef
from implementations.voicing_characteristics import VoicingCharacteristicsCalculator


class VoicingSelector:
    """Selects the best voicing to minimize hand movement."""

    def __init__(self, characteristics_calculator: VoicingCharacteristicsCalculator):
        self._calc = characteristics_calculator

    def select_best(
        self,
        target: Union[ChordVoicing, VoicingRef],
        anchor: Union[ChordVoicing, VoicingRef],
        options: List[Union[ChordVoicing, VoicingRef]],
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
            open_penalty = 20 if (anchor_chars["handCenter"] > 2 and cur["isOpen"]) else 0
            total = local_diff + global_diff + style_diff + open_penalty

            if total < low_score:
                low_score = total
                best_id = voicing.id

        if best_id is None:
            return options[0].id
        return best_id
