"""Calculates characteristics of a voicing from fret positions."""

from typing import Any, Dict, List, Union


class VoicingCharacteristicsCalculator:
    """Extracts hand position, string count, and open-ness from a fret array."""

    def calculate(self, tab_array: List[Union[int, str]]) -> Dict[str, Any]:
        if not isinstance(tab_array, list):
            return {"handCenter": 0, "strings": 0, "isOpen": False}

        strings_used = 0
        min_fret = 99
        max_fret = 0

        for fret in tab_array:
            if fret not in ("x", "X"):
                strings_used += 1
                try:
                    f = int(fret)
                    if f > 0:
                        if f < min_fret:
                            min_fret = f
                        if f > max_fret:
                            max_fret = f
                    elif f == 0:
                        min_fret = 0
                except ValueError:
                    pass

        hand_center = 0
        if min_fret == 0 and strings_used > 0:
            hand_center = 0
        elif (min_fret + max_fret) > 0:
            hand_center = (min_fret + max_fret) / 2

        return {
            "handCenter": hand_center,
            "strings": strings_used,
            "isOpen": min_fret == 0 and strings_used > 0,
        }
