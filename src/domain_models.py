from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class Fingering:
    """
    Represents a single, immutable guitar chord fingering.
    Uses a tuple to ensure immutability, making it hashable.
    """

    frets: tuple[Union[int, str], ...]

    def __post_init__(self):
        if len(self.frets) != 6:
            raise ValueError("Fingering must have exactly 6 values for 6 strings.")

    def __str__(self) -> str:
        return f"EADGBe: {' '.join(map(str, self.frets))}"
