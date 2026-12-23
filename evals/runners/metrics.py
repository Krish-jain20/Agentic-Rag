"""Plain functions, no I/O, so each score can be checked by hand in a test."""

import math

from evals.runners.dataset import Source


def recall_at_k(found: list[Source], expected: list[Source], k: int) -> float:
    """Share of the needed pages that appear in the first k results."""
    return len(set(expected) & set(found[:k])) / len(set(expected))


def precision_at_k(found: list[Source], expected: list[Source], k: int) -> float:
    """Share of the first k results that come from a needed page."""
    return sum(s in expected for s in found[:k]) / k


def reciprocal_rank(found: list[Source], expected: list[Source]) -> float:
    """1 for a needed page in first place, 1/2 for second place, 0 if none was found."""
    return next((1 / rank for rank, s in enumerate(found, start=1) if s in expected), 0.0)


def percentile(values: list[float], share: float) -> float:
    """Nearest-rank percentile: always one of the measured values."""
    ordered = sorted(values)
    return ordered[max(0, math.ceil(share * len(ordered)) - 1)]
