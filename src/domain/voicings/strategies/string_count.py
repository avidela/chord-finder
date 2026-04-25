"""Penalty for string count difference between target and candidate."""

from domain.voicings.strategies import CandidateVoicing, ScoringStrategy


class StringCountStrategy(ScoringStrategy):
    """Style penalty: |target_played - candidate_played| * 1.5."""

    def score(
        self,
        target_frets: list,
        anchor_frets: list,
        candidate: CandidateVoicing,
        context: dict,
    ) -> float:
        target_count = sum(1 for f in target_frets if str(f) != "x")
        cur_count = sum(1 for f in candidate.frets if str(f) != "x")
        return abs(target_count - cur_count) * 1.5
