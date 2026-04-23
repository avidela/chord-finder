from domain_models import Fingering
from services import TabFormatter


class TabStyleFormatter(TabFormatter):
    """
    Formats a Fingering object into a classic multi-line text-based tab.
    """

    def format(self, fingering: Fingering) -> str:
        """
        Creates a string like:
        e|---0---|
        B|---1---|
        G|---0---|
        D|---2---|
        A|---3---|
        E|---x---|
        """
        strings = ["e", "B", "G", "D", "A", "E"]
        tab_lines = []

        # frets are stored EADGBe, but we want to display eBGDAE
        frets_for_display = reversed(fingering.frets)

        for i, fret in enumerate(frets_for_display):
            tab_lines.append(f"{strings[i]}|---{fret}---|")

        return "\\n".join(tab_lines)
