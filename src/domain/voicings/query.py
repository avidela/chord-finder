"""Queries chord voicings from the database, falling back to dynamic generation."""

from typing import List, Union

from pychord import Chord

from domain.fretboard.calculator import FingeringCalculator
from domain.interfaces import FrettingService, VoicingNamer
from domain.voicings.models import ChordVoicing, VoicingRef
from infrastructure.persistence.base import db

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


class ChordVoicingQueryHelper:
    """Returns all available voicings for a chord, DB-backed or dynamic."""

    def __init__(
        self,
        fretting_service: FrettingService,
        fingering_calculator: FingeringCalculator | None = None,
        voicing_namer: VoicingNamer | None = None,
    ):
        self._fretting_service = fretting_service
        self._fingering_calculator = fingering_calculator or FingeringCalculator()
        self._voicing_namer = voicing_namer

    def get_voicings(self, chord_name: str) -> List[Union[ChordVoicing, VoicingRef]]:
        root = self._parse_root(chord_name)
        quality = self._parse_quality(chord_name)
        notes = Chord(chord_name).components()

        db_voicings = self._find_db_voicings(root, quality, notes)
        if db_voicings:
            return db_voicings
        return self._generate_dynamic_voicings(chord_name, root, quality, notes)

    @staticmethod
    def _parse_root(chord_name: str) -> str:
        return Chord(chord_name).root

    @staticmethod
    def _parse_quality(chord_name: str) -> str:
        c = Chord(chord_name)
        return _QUALITY_MAP.get(str(c.quality), str(c.quality))

    @staticmethod
    def _find_db_voicings(
        root: str, quality: str, notes: List[str]
    ) -> List[ChordVoicing]:
        return (
            db.session.query(ChordVoicing)
            .filter(
                ChordVoicing.root == root,
                ChordVoicing.quality == quality,
            )
            .all()
        )

    def _generate_dynamic_voicings(
        self, chord_name: str, root: str, quality: str, notes: List[str]
    ) -> List[VoicingRef]:
        fingerings = self._fretting_service.find_fingerings(notes)
        refs = []
        for i, f in enumerate(fingerings):
            frets_list = list(f.frets)
            fingers_list = self._fingering_calculator.calculate(frets_list)
            if not self._fingering_calculator.is_valid(frets_list, fingers_list):
                continue
            name = (
                self._voicing_namer.name(frets_list, fingers_list)
                if self._voicing_namer
                else f"{chord_name} voicing {i + 1}"
            )
            refs.append(
                VoicingRef(
                    id=-(i + 1),
                    root=root,
                    quality=quality,
                    name=name,
                    frets=frets_list,
                    fingers=fingers_list,
                )
            )
        return refs
