import json
from typing import List, Union

from sqlalchemy import cast, String
from pychord import Chord

from domain_models import db, ChordVoicing
from implementations.voicing_ref import VoicingRef
from services import FrettingService


class ChordVoicingQueryHelper:
    """Queries ChordVoicing objects, falling back to dynamic generation."""

    _QUALITY_MAP = {
        "": "major",
        "m": "minor",
        "7": "7",
        "maj7": "maj7",
        "sus2": "sus2",
        "sus4": "sus4",
        "5": "5",
        "m7": "min7",
        "min7": "min7",
    }

    def __init__(self, fretting_service: FrettingService):
        self._fretting_service = fretting_service

    def get_voicings(self, chord_name: str) -> List[Union[ChordVoicing, VoicingRef]]:
        """Returns all available voicings for a chord, DB-backed or dynamic."""
        root = self._parse_root(chord_name)
        quality = self._parse_quality(chord_name)
        notes = Chord(chord_name).components()

        # Try DB first
        db_voicings = self._find_db_voicings(root, quality, notes)
        if db_voicings:
            return db_voicings

        # Fall back to dynamic generation
        return self._generate_dynamic_voicings(chord_name, root, quality, notes)

    def _parse_root(self, chord_name: str) -> str:
        return Chord(chord_name).root

    def _parse_quality(self, chord_name: str) -> str:
        c = Chord(chord_name)
        return self._QUALITY_MAP.get(str(c.quality), str(c.quality))

    def _find_db_voicings(self, root: str, quality: str, notes: List[str]) -> List[ChordVoicing]:
        fingerings = self._fretting_service.find_fingerings(notes)
        matches = []
        for f in fingerings:
            match = db.session.query(ChordVoicing).filter(
                ChordVoicing.root == root,
                ChordVoicing.quality == quality,
                cast(ChordVoicing.frets, String) == json.dumps(list(f.frets)),
            ).first()
            if match:
                matches.append(match)
        if not matches:
            matches = db.session.query(ChordVoicing).filter(
                ChordVoicing.root == root,
                ChordVoicing.quality == quality,
            ).all()
        return matches

    def _generate_dynamic_voicings(
        self, chord_name: str, root: str, quality: str, notes: List[str]
    ) -> List[VoicingRef]:
        fingerings = self._fretting_service.find_fingerings(notes)
        refs = []
        for i, f in enumerate(fingerings):
            refs.append(VoicingRef(
                id=-(i + 1),  # negative IDs for dynamic voicings
                root=root,
                quality=quality,
                name=f"{chord_name} voicing {i + 1}",
                frets=list(f.frets),
                fingers=[0] * 6,
            ))
        return refs
