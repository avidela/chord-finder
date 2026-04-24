"""Computes guitar finger assignments from fret positions.

The algorithm guarantees that each finger number (1-4) only ever appears
at a single fret position — no finger can be on two different frets.

Each unique fret position gets exactly one finger number, and all strings
at that fret share it (barre allowed at any position, not just the lowest).
Finger numbers are assigned in ascending order of fret positions.
"""

from typing import List, Union


class FingeringCalculator:
    """Assigns finger numbers (1-4) to fretted strings given a fret array.

    Invariants
    ----------
    * A finger number never appears at two different fret positions.
    * Each unique fret position gets its own finger number.
    * All strings at the same fret share the same finger (barre).
    * Lowest fret → finger 1, next → finger 2, etc.
    """

    def calculate(
        self, frets: List[Union[int, str]]
    ) -> List[Union[int, str]]:
        """Return a 6-element finger array for the given fret array."""
        result: List[Union[int, str]] = list(frets)  # copy; overwrite below

        # Collect unique non-zero non-x fret positions, sorted ascending
        unique_frets: List[int] = sorted(
            {int(f) for f in frets if isinstance(f, int) and f > 0}
        )
        if not unique_frets:
            return result  # all open / muted — nothing to assign

        for i in range(6):
            val = frets[i]
            if isinstance(val, int) and val > 0:
                position = unique_frets.index(val)
                result[i] = min(position + 1, 4)  # 1-indexed, cap at 4

        return result
