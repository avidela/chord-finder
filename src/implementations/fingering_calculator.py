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

    def is_valid(self, frets: List[Union[int, str]], fingers: List[Union[int, str]]) -> bool:
        """Check whether the assigned finger pattern is physically playable.

        A finger assigned to the same fret on multiple strings implies a partial
        barre. That's impossible when an intervening string has a LOWER fret than
        the barre — the barre finger would block access to that lower fret.
        Strings with HIGHER frets are fine (the barre finger sits behind them).
        """
        # Group strings by finger number
        finger_strings: dict[int, list[tuple[int, int]]] = {}
        for s in range(6):
            f = fingers[s]
            fr = frets[s]
            if isinstance(f, int) and f > 0 and isinstance(fr, int) and fr > 0:
                finger_strings.setdefault(f, []).append((s, fr))

        for finger, positions in finger_strings.items():
            if len(positions) < 2:
                continue  # single string, no barre issue

            barre_fret = positions[0][1]  # all positions have same fret
            string_indices = sorted([p[0] for p in positions])

            # Check each gap between consecutive barred strings
            for i in range(len(string_indices) - 1):
                gap_start = string_indices[i]
                gap_end = string_indices[i + 1]
                if gap_end - gap_start <= 1:
                    continue  # adjacent strings, fine

                # There are strings in between — check none has a lower fret
                for mid in range(gap_start + 1, gap_end):
                    mid_finger = fingers[mid]
                    mid_fret = frets[mid]
                    # Fretted intervening string with LOWER fret than barre -> blocked
                    if (
                        isinstance(mid_finger, int) and mid_finger > 0
                        and isinstance(mid_fret, int) and mid_fret > 0
                        and mid_fret < barre_fret
                    ):
                        return False

        return True
