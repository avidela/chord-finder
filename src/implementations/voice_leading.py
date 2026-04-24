from typing import List, Union

from domain_models import ChordVoicing, Fingering
from implementations.voicing_ref import VoicingRef
from services import VoiceLeadingService, ChordService
from implementations.voicing_characteristics import VoicingCharacteristicsCalculator
from implementations.voicing_selector import VoicingSelector
from implementations.chord_voicing_query_helper import ChordVoicingQueryHelper


Voicing = Union[ChordVoicing, VoicingRef]


class StandardVoiceLeadingService(VoiceLeadingService):
    """Minimizes hand movement by picking voicings close to previous chord."""

    def __init__(
        self,
        chord_service: ChordService,
        voicing_characteristics_calculator: VoicingCharacteristicsCalculator,
        voicing_selector: VoicingSelector,
        chord_voicing_query_helper: ChordVoicingQueryHelper,
    ):
        self._chord_service = chord_service
        self._characteristics = voicing_characteristics_calculator
        self._selector = voicing_selector
        self._helper = chord_voicing_query_helper

    def find_voice_led_progression(
        self, chord_names: List[str], initial_voicing_id: int = None
    ) -> List[dict]:
        result = []

        # First chord (anchor)
        all_v = self._helper.get_voicings(chord_names[0])
        if not all_v:
            raise ValueError(f"No voicings for: {chord_names[0]}")

        anchor: Voicing
        if initial_voicing_id is not None:
            anchor = ChordVoicing.query.get(initial_voicing_id)
            if not anchor:
                raise ValueError(f"Voicing ID {initial_voicing_id} not found.")
        else:
            anchor = all_v[0]

        result.append(self._voicing_to_dict(chord_names[0], anchor))
        previous = anchor

        # Subsequent chords
        for name in chord_names[1:]:
            options = self._helper.get_voicings(name)
            if not options:
                raise ValueError(f"No voicings for: {name}")

            best_id = self._selector.select_best(previous, anchor, options)
            chosen = next((v for v in options if v.id == best_id), options[0])

            result.append(self._voicing_to_dict(name, chosen))
            previous = chosen

        return result

    @staticmethod
    def _voicing_to_dict(chord_name: str, v: Voicing) -> dict:
        return {
            "chord_name": chord_name,
            "voicing_id": v.id,
            "voicing_frets": v.frets,
            "voicing_fingers": v.fingers,
            "voicing_name": v.name,
        }
