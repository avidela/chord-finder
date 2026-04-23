import json
from typing import List, Union
from sqlalchemy import cast, String
from pychord import Chord # New import

from domain_models import db, ChordVoicing, Fingering
from services import FrettingService


class ChordVoicingQueryHelper:
    """
    Helper class to query ChordVoicing objects from the database.
    Encapsulates the logic for matching frettings and parsing chord names.
    """
    
    # Mapping from pychord quality to our ChordVoicing.quality in DB
    _QUALITY_MAP = {
        '': 'major',     # C -> major
        'm': 'minor',    # Am -> minor
        '7': '7',        # C7 -> 7
        'maj7': 'maj7',  # Cmaj7 -> maj7
        'sus2': 'sus2',
        'sus4': 'sus4',
        '5': '5',
        'min7': 'min7',  # Am7 -> min7
        # Add more mappings as needed to cover all MOCK_DB qualities
    }

    def __init__(self, fretting_service: FrettingService):
        self._fretting_service = fretting_service

    def _parse_chord_root(self, chord_name: str) -> str:
        """Extracts the root note from a chord name string using pychord."""
        try:
            chord = Chord(chord_name)
            return chord.root
        except ValueError:
            raise ValueError(f"Could not parse root from chord name: {chord_name}")

    def _parse_chord_quality(self, chord_name: str) -> str:
        """Extracts the chord quality from a chord name string using pychord."""
        try:
            chord = Chord(chord_name)
            return self._QUALITY_MAP.get(str(chord.quality), str(chord.quality))
        except ValueError:
            raise ValueError(f"Could not parse quality from chord name: {chord_name}")

    def find_matching_voicings(self, chord_name: str, notes: List[str]) -> List[ChordVoicing]:
        """
        Finds ChordVoicing objects from the DB that match the given chord name and notes.
        Uses fretting_service to generate possible fingerings and then queries the DB.
        """
        all_possible_fingerings = self._fretting_service.find_fingerings(notes)
        
        matching_voicings = []
        for fingering in all_possible_fingerings:
            # Fix for JSON comparison: compare with JSON string representation of list.
            voicing_match = db.session.query(ChordVoicing).filter(
                ChordVoicing.root == self._parse_chord_root(chord_name),
                ChordVoicing.quality == self._parse_chord_quality(chord_name),
                cast(ChordVoicing.frets, String) == json.dumps(list(fingering.frets))
            ).first()
            if voicing_match:
                matching_voicings.append(voicing_match)
        
        return matching_voicings

    def find_fallback_voicings(self, chord_name: str) -> List[ChordVoicing]:
        """
        Finds any ChordVoicing objects matching the root and quality, as a fallback
        when specific fretting matches are not found.
        """
        chord_root = self._parse_chord_root(chord_name)
        chord_quality = self._parse_chord_quality(chord_name)
        
        fallback_voicings = db.session.query(ChordVoicing).filter(
            ChordVoicing.root == chord_root,
            ChordVoicing.quality == chord_quality
        ).all()
        return fallback_voicings
