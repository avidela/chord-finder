from typing import List, Dict, Any, Union

class VoicingCharacteristicsCalculator:
    """
    Calculates characteristics of a fingering based on its fret positions.
    Python port of the getCharacteristics function from index_2.html.
    """
    def calculate(self, tab_array: List[Union[int, str]]) -> Dict[str, Any]:
        if not isinstance(tab_array, list):
            return {"handCenter": 0, "strings": 0, "isOpen": False}

        sum_frets = 0
        count_frets = 0
        strings_used = 0
        min_fret = 99
        max_fret = 0

        for fret in tab_array:
            if fret != 'x' and fret != 'X':
                strings_used += 1
                try:
                    f = int(fret)
                    if f > 0:
                        sum_frets += f
                        count_frets += 1
                        if f < min_fret:
                            min_fret = f
                        if f > max_fret:
                            max_fret = f
                    elif f == 0:
                        min_fret = 0  # Mark as open string present
                except ValueError:
                    # Ignore non-numeric frets like 'x' or malformed data
                    pass
        
        hand_center = 0
        if min_fret == 0 and strings_used > 0: # If open strings, center is 0
            hand_center = 0
        elif count_frets > 0: # Otherwise, calculate average of fretted notes
            hand_center = (min_fret + max_fret) / 2

        return {
            "handCenter": hand_center,
            "strings": strings_used,
            "isOpen": min_fret == 0 and strings_used > 0,
        }
