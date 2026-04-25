"""Memory bonus for reusing the same voicing ID as a previous occurrence."""

from domain.voicings.strategies import CandidateVoicing, ScoringStrategy


class MemoryBonusStrategy(ScoringStrategy):
    """Give -30 bonus if this voicing ID matches the memory_voicing_id context."""

    def score(
        self,
        target_frets: list,
        anchor_frets: list,
        candidate: CandidateVoicing,
        context: dict,
    ) -> float:
        mem_id = context.get("memory_voicing_id")
        if mem_id is None:
            return 0.0
        return -30.0 if candidate.id == mem_id else 0.0
