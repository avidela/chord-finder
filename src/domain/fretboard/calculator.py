"""Computes guitar finger assignments and validates physical playability."""

from typing import List, Union


class FingeringCalculator:
    """Assigns finger numbers (1-4) and validates physical playability."""

    def calculate(self, frets: List[Union[int, str]]) -> List[Union[int, str]]:
        result: List[Union[int, str]] = list(frets)
        unique_frets: List[int] = sorted(
            {int(f) for f in frets if isinstance(f, int) and f > 0}
        )
        if not unique_frets:
            return result

        for i in range(6):
            val = frets[i]
            if isinstance(val, int) and val > 0:
                position = unique_frets.index(val)
                result[i] = min(position + 1, 4)
        return result

    def is_valid(
        self, frets: List[Union[int, str]], fingers: List[Union[int, str]]
    ) -> bool:
        """A non-contiguous barre is impossible when an intervening string has a
        LOWER fret than the barre — the barre finger would block access to it."""
        finger_strings: dict[int, list[tuple[int, int]]] = {}
        for s in range(6):
            f = fingers[s]
            fr = frets[s]
            if isinstance(f, int) and f > 0 and isinstance(fr, int) and fr > 0:
                finger_strings.setdefault(f, []).append((s, fr))

        for _finger, positions in finger_strings.items():
            if len(positions) < 2:
                continue
            barre_fret = positions[0][1]
            string_indices = sorted([p[0] for p in positions])
            for i in range(len(string_indices) - 1):
                gap_start = string_indices[i]
                gap_end = string_indices[i + 1]
                if gap_end - gap_start <= 1:
                    continue
                for mid in range(gap_start + 1, gap_end):
                    mid_finger = fingers[mid]
                    mid_fret = frets[mid]
                    if (
                        isinstance(mid_finger, int)
                        and mid_finger > 0
                        and isinstance(mid_fret, int)
                        and mid_fret > 0
                        and mid_fret < barre_fret
                    ):
                        return False
        return True
