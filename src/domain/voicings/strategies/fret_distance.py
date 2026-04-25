"""Penalty for per-string fret distance from target (local) and anchor (global)."""

from domain.voicings.strategies import CandidateVoicing, ScoringStrategy


class FretDistanceStrategy(ScoringStrategy):
    """Score = distance(target, candidate)*4 + distance(anchor, candidate)*2.

    Each per-string move costs its fret difference for played strings,
    0 for release, and 1 for adding a string.
    """

    def score(
        self,
        target_frets: list,
        anchor_frets: list,
        candidate: CandidateVoicing,
        context: dict,
    ) -> float:
        return (
            self.dist(target_frets, candidate.frets) * 4
            + self.dist(anchor_frets, candidate.frets) * 2
        )

    @staticmethod
    def dist(a: list, b: list) -> int:
        d = 0
        for i in range(6):
            af = a[i] if i < len(a) else "x"
            bf = b[i] if i < len(b) else "x"
            a_on, b_on = str(af) != "x", str(bf) != "x"
            if a_on and b_on:
                d += abs(int(af) - int(bf))
            elif not a_on and b_on:
                d += 1
        return d
