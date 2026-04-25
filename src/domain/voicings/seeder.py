"""Generates all possible chord voicings for database seeding."""

from typing import Iterator, List

from domain.fretboard.calculator import FingeringCalculator
from domain.interfaces import ChordService, FrettingService, VoicingNamer
from domain.voicings.insights import compute_insights
from domain.voicings.models import ChordVoicing


class VoicingSeeder:
    """Generates ChordVoicing instances for all chromatic roots × qualities."""

    QUALITY_MAP: dict[str, str] = {
        "": "major",
        "m": "minor",
        "7": "7",
        "maj7": "maj7",
        "m7": "min7",
        "sus2": "sus2",
        "sus4": "sus4",
        "5": "5",
    }

    ROOTS: List[str] = [
        "A",
        "A#",
        "B",
        "C",
        "C#",
        "D",
        "D#",
        "E",
        "F",
        "F#",
        "G",
        "G#",
    ]

    def __init__(
        self,
        fretting_service: FrettingService,
        chord_service: ChordService,
        fingering_calculator: FingeringCalculator | None = None,
        voicing_namer: VoicingNamer | None = None,
    ):
        self._fretting_service = fretting_service
        self._chord_service = chord_service
        self._fingering_calculator = fingering_calculator or FingeringCalculator()
        self._voicing_namer = voicing_namer

    def generate_all(self) -> Iterator[ChordVoicing]:
        for root in self.ROOTS:
            for suffix, quality in self.QUALITY_MAP.items():
                chord_name = root + suffix
                try:
                    notes = self._chord_service.get_notes(chord_name)
                except ValueError:
                    continue
                fingerings = self._fretting_service.find_fingerings(notes)
                for i, f in enumerate(fingerings):
                    frets_list = list(f.frets)
                    fingers_list = self._fingering_calculator.calculate(frets_list)
                    if not self._fingering_calculator.is_valid(
                        frets_list, fingers_list
                    ):
                        continue
                    name = (
                        self._voicing_namer.name(frets_list, fingers_list)
                        if self._voicing_namer
                        else f"{chord_name} voicing {i + 1}"
                    )
                    insights = compute_insights(root, quality, frets_list)
                    yield ChordVoicing(
                        root=root,
                        quality=quality,
                        name=name,
                        frets=frets_list,
                        fingers=fingers_list,
                        insights=insights,
                    )

    @property
    def chord_count(self) -> int:
        return len(self.ROOTS) * len(self.QUALITY_MAP)
