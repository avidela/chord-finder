from abc import ABC, abstractmethod
from typing import List, Dict, Union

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


class KeyService(ABC):
    """An interface for a service that provides diatonic key information."""

    @abstractmethod
    def get_diatonic_chords(self, key: str) -> Dict:
        """Returns diatonic chords for a given key."""
        pass

    @abstractmethod
    def get_common_progressions(self) -> List[Dict]:
        """Returns common chord progressions."""
        pass


class VoicingNamer(ABC):
    """An interface for a service that generates human-readable names for chord voicings."""

    @abstractmethod
    def name(self, frets: List[Union[int, str]], fingers: List[Union[int, str]]) -> str:
        """
        Returns a descriptive name for a voicing given its fret and finger arrays.
        Example: 'Open (x02220)' or 'Barre 5fr (577655)'
        """
        pass


class TheoryService(ABC):
    """An interface for a service that provides music theory insights."""

    @abstractmethod
    def get_chord_spelling(self, chord_name: str) -> Dict:
        """Returns note spelling and interval formula for a chord."""
        pass

    @abstractmethod
    def get_available_qualities(self) -> List[str]:
        """Returns all available chord quality types."""
        pass
