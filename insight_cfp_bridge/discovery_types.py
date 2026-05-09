"""Discovery type definitions for the insight engine."""

from dataclasses import dataclass


@dataclass
class Discovery:
    """A discovery from the insight engine."""

    type: str           # norm_resonance, phase_transition, symmetry_breaking, topological_invariant
    parameters: dict    # type-specific data
    surprise: float     # 0-1, how surprising
    confidence: float   # 0-1, how confident
    frontier_size: int  # remaining frontier items
    experiment: str     # which experiment generated this
    iteration: int      # which iteration
