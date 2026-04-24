"""Abstract interfaces for all domain services."""

from abc import ABC, abstractmethod
from typing import Dict, List, Union

from domain.fretboard.models import Fingering


class ChordService(ABC):
    @abstractmethod
    def get_notes(self, chord_name: str) -> List[str]:
        raise ValueError(f"'{chord_name}' is not a valid chord name.")


class PlayabilityFilter(ABC):
    @abstractmethod
    def is_playable(self, fingering: Fingering) -> bool:
        pass


class FrettingService(ABC):
    @abstractmethod
    def find_fingerings(self, notes: List[str]) -> List[Fingering]:
        pass


class TabFormatter(ABC):
    @abstractmethod
    def format(self, fingering: Fingering) -> str:
        pass


class VoiceLeadingService(ABC):
    @abstractmethod
    def find_voice_led_progression(
        self, chord_names: List[str], initial_voicing_id: int = None
    ) -> List[dict]:
        pass


class KeyService(ABC):
    @abstractmethod
    def get_diatonic_chords(self, key: str) -> Dict:
        pass

    @abstractmethod
    def get_common_progressions(self) -> List[Dict]:
        pass


class TheoryService(ABC):
    @abstractmethod
    def get_chord_spelling(self, chord_name: str) -> Dict:
        pass

    @abstractmethod
    def get_available_qualities(self) -> List[str]:
        pass


class VoicingNamer(ABC):
    @abstractmethod
    def name(self, frets: List[Union[int, str]], fingers: List[Union[int, str]]) -> str:
        pass
