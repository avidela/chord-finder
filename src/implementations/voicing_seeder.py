"""Service that generates all possible chord voicings for database seeding."""

from typing import Iterator, List

from services import FrettingService, ChordService, VoicingNamer
from domain_models import ChordVoicing
from implementations.fingering_calculator import FingeringCalculator


class VoicingSeeder:
    """Generates ChordVoicing instances for all chromatic roots × qualities.

    Depends on FrettingService (to find fingerings from note sets) and
    ChordService (to resolve chord names to notes).  New qualities can be
    added by extending the QUALITY_MAP — no other code changes needed.

    This is a one-shot utility used by the seed-db CLI command, not part of
    the runtime request path.
    """

    # pychord-style suffix → UI quality string.
    # Keep this as the single source of truth for seeding.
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

    # All 12 chromatic roots.
    ROOTS: List[str] = [
        "A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#",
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
        """Yield a ChordVoicing for every playable fingering of every chord.

        Iterates over all (root × quality) combinations, resolves each chord
        name to its constituent notes, and finds every playable fingering on
        a standard-tuned guitar.
        """
        for root in self.ROOTS:
            for suffix, quality in self.QUALITY_MAP.items():
                chord_name = root + suffix

                try:
                    notes = self._chord_service.get_notes(chord_name)
                except ValueError:
                    continue  # skip unsupported chords silently

                fingerings = self._fretting_service.find_fingerings(notes)

                for i, f in enumerate(fingerings):
                    frets_list = list(f.frets)
                    fingers_list = self._fingering_calculator.calculate(frets_list)
                    if not self._fingering_calculator.is_valid(frets_list, fingers_list):
                        continue  # skip physically impossible voicings
                    name = self._voicing_namer.name(frets_list, fingers_list) if self._voicing_namer else f"{chord_name} voicing {i + 1}"
                    yield ChordVoicing(
                        root=root,
                        quality=quality,
                        name=name,
                        frets=frets_list,
                        fingers=fingers_list,
                    )

    @property
    def chord_count(self) -> int:
        """Number of (root, quality) combinations the seeder will attempt."""
        return len(self.ROOTS) * len(self.QUALITY_MAP)
