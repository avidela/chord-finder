from typing import List, Dict, Any, Optional
import json

from domain_models import db, ChordVoicing, Fingering
from services import VoiceLeadingService, ChordService, FrettingService
from implementations.voicing_characteristics import VoicingCharacteristicsCalculator
from implementations.voicing_selector import VoicingSelector
from implementations.chord_voicing_query_helper import ChordVoicingQueryHelper


class StandardVoiceLeadingService(VoiceLeadingService):
    """
    Implements the voice leading logic, minimizing hand movement between chords.
    This service orchestrates various helper components.
    """
    def __init__(
        self,
        chord_service: ChordService,
        fretting_service: FrettingService,
        voicing_characteristics_calculator: VoicingCharacteristicsCalculator,
        voicing_selector: VoicingSelector,
        chord_voicing_query_helper: ChordVoicingQueryHelper,
    ):
        self._chord_service = chord_service
        self._fretting_service = fretting_service
        self._voicing_characteristics_calculator = voicing_characteristics_calculator
        self._voicing_selector = voicing_selector
        self._chord_voicing_query_helper = chord_voicing_query_helper

    def find_voice_led_progression(self, chord_names: List[str], initial_voicing_id: int = None) -> List[dict]:
        """
        Calculates the best voice-led progression for a list of chord names.
        """
        progression_result = []
        
        # --- Handle the first chord in the progression (anchor) ---
        first_chord_name = chord_names[0]
        first_chord_notes = self._chord_service.get_notes(first_chord_name)
        
        first_chord_all_voicings_db = self._chord_voicing_query_helper.find_matching_voicings(
            first_chord_name,
            first_chord_notes
        )
        if not first_chord_all_voicings_db:
            first_chord_all_voicings_db = self._chord_voicing_query_helper.find_fallback_voicings(first_chord_name)
            if not first_chord_all_voicings_db:
                raise ValueError(f"No voicings found for the first chord: {first_chord_name}")

        anchor_voicing: ChordVoicing
        if initial_voicing_id:
            initial = ChordVoicing.query.get(initial_voicing_id)
            if not initial:
                raise ValueError(f"Initial voicing with ID {initial_voicing_id} not found.")
            anchor_voicing = initial
        else:
            anchor_voicing = first_chord_all_voicings_db[0] # Default to first available
        
        progression_result.append({
            "chord_name": first_chord_name,
            "voicing_id": anchor_voicing.id,
            "voicing_frets": anchor_voicing.frets,
            "voicing_fingers": anchor_voicing.fingers,
            "voicing_name": anchor_voicing.name,
        })
        
        previous_voicing = anchor_voicing

        # --- Iterate through the rest of the progression ---
        for i in range(1, len(chord_names)):
            current_chord_name = chord_names[i]
            current_chord_notes = self._chord_service.get_notes(current_chord_name)
            
            current_chord_all_voicings_db = self._chord_voicing_query_helper.find_matching_voicings(
                current_chord_name,
                current_chord_notes
            )
            if not current_chord_all_voicings_db:
                current_chord_all_voicings_db = self._chord_voicing_query_helper.find_fallback_voicings(current_chord_name)
                if not current_chord_all_voicings_db:
                    raise ValueError(f"No voicings found for chord: {current_chord_name}")

            # Find the best voicing among them
            best_voicing_id = self._voicing_selector.select_best(
                previous_voicing,
                anchor_voicing,
                current_chord_all_voicings_db
            )
            
            chosen_voicing = next((v for v in current_chord_all_voicings_db if v.id == best_voicing_id), None)
            
            if not chosen_voicing: # Should not happen if select_best returns a valid ID
                chosen_voicing = current_chord_all_voicings_db[0] # Fallback


            progression_result.append({
                "chord_name": current_chord_name,
                "voicing_id": chosen_voicing.id,
                "voicing_frets": chosen_voicing.frets,
                "voicing_fingers": chosen_voicing.fingers,
                "voicing_name": chosen_voicing.name,
            })
            previous_voicing = chosen_voicing
        
        return progression_result