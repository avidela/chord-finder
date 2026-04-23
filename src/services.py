from abc import ABC, abstractmethod
from typing import List

from domain_models import Fingering


class ChordService(ABC):
    """An interface for a service that provides musical chord information."""

    @abstractmethod
    def get_notes(self, chord_name: str) -> List[str]:
        """
        Returns the constituent notes of a chord.

        Raises:
            ValueError: If the chord name is invalid.
        """
        pass


class PlayabilityFilter(ABC):
    """An interface for a filter that determines if a fingering is playable."""

    @abstractmethod
    def is_playable(self, fingering: Fingering) -> bool:
        """Returns True if the fingering is deemed playable."""
        pass


class FrettingService(ABC):
    """An interface for a service that finds chord fingerings on a fretboard."""

    @abstractmethod
    def find_fingerings(self, notes: List[str]) -> List[Fingering]:
        """Finds all possible fingerings for a given set of notes."""
        pass


class TabFormatter(ABC):
    """An interface for a service that formats a Fingering into a string."""

    @abstractmethod
    def format(self, fingering: Fingering) -> str:
        """Returns a string representation of the fingering (e.g., a tab)."""
        pass


class VoiceLeadingService(ABC):
    """An interface for a service that calculates optimal voice leading."""

    @abstractmethod
    def find_voice_led_progression(self, chord_names: List[str], initial_voicing_id: int = None) -> List[dict]:
        """
        Calculates the best voice-led progression for a list of chord names.
        Returns a list of dicts, each representing a chosen ChordVoicing.
        """
        pass
