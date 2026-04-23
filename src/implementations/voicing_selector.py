from typing import List, Dict, Any, Optional

from domain_models import ChordVoicing
from implementations.voicing_characteristics import VoicingCharacteristicsCalculator


class VoicingSelector:
    """
    Selects the best voicing from a list of available voicings based on
    minimizing hand movement, using characteristics provided by
    VoicingCharacteristicsCalculator.
    Python port of the findBestVoicing function from index_2.html.
    """
    def __init__(self, characteristics_calculator: VoicingCharacteristicsCalculator):
        self._characteristics_calculator = characteristics_calculator

    def select_best(
        self,
        target_voicing: ChordVoicing,
        anchor_voicing: ChordVoicing,
        available_voicings: List[ChordVoicing]
    ) -> int:
        """
        Finds the ID of the best voicing from available_voicings that minimizes
        hand movement from target_voicing, also considering an anchor_voicing
        for progression style.
        """
        target_chars = self._characteristics_calculator.calculate(target_voicing.frets)
        anchor_chars = self._characteristics_calculator.calculate(anchor_voicing.frets)

        best_voicing_id: Optional[int] = None
        low_score = float('inf')

        for voicing in available_voicings:
            current_chars = self._characteristics_calculator.calculate(voicing.frets)

            # Heuristic calculation from frontend JS
            local_diff = abs(target_chars["handCenter"] - current_chars["handCenter"]) * 4
            global_diff = abs(anchor_chars["handCenter"] - current_chars["handCenter"]) * 2
            style_diff = abs(target_chars["strings"] - current_chars["strings"]) * 1.5
            
            # Penalty for opening up if previous was fretted high
            open_penalty = 0
            if anchor_chars["handCenter"] > 2 and current_chars["isOpen"]:
                open_penalty = 20

            total_score = local_diff + global_diff + style_diff + open_penalty
            
            if total_score < low_score:
                low_score = total_score
                best_voicing_id = voicing.id
        
        if best_voicing_id is None: # Fallback to first available if no best is found
            # This should ideally not happen if available_voicings is never empty.
            # However, to be robust, we ensure a return value.
            if available_voicings:
                return available_voicings[0].id
            else:
                # If no available voicings at all, raise an error or return a specific indicator
                raise ValueError("No available voicings to select from.")
        
        return best_voicing_id
