from dataclasses import dataclass
from typing import Union, List


@dataclass(frozen=True)
class VoicingRef:
    """Lightweight voicing ref compatible with ChordVoicing, not DB-bound.

    Used when fingerings are generated dynamically by the fretting service
    rather than looked up from the database.
    """

    id: int  # synthetic negative ID to distinguish from DB records
    root: str
    quality: str
    name: str
    frets: List[Union[int, str]]
    fingers: List[Union[int, str]]
