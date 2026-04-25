"""Shape continuity bonus for matching active strings of a reference chord."""

from domain.voicings.strategies import CandidateVoicing, ScoringStrategy


class ShapeContinuityStrategy(ScoringStrategy):
    """Prefer candidates whose active strings match the preferred set.

    - Exact match of active strings: -30
    - Overlap of 2+ strings: -10
    """

    def score(
        self,
        target_frets: list,
        anchor_frets: list,
        candidate: CandidateVoicing,
        context: dict,
    ) -> float:
        preferred = context.get("preferred_strings")
        if preferred is None:
            return 0.0

        active = {i for i, f in enumerate(candidate.frets) if str(f) != "x"}
        overlap = active & preferred

        if active == preferred:
            return -30.0
        if len(overlap) >= 2:
            return -10.0
        return 0.0
