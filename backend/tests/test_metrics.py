from pathlib import Path

import pytest

from evals.runners import results
from evals.runners.dataset import Source
from evals.runners.metrics import percentile, precision_at_k, recall_at_k, reciprocal_rank

A, B, C, D = (Source(file=f, page=1) for f in "abcd")


def test_recall_counts_needed_pages_once() -> None:
    assert recall_at_k([A, A, C], [A, B], k=3) == 0.5
    assert recall_at_k([C, A], [A], k=1) == 0.0


def test_precision_counts_every_result() -> None:
    assert precision_at_k([A, A, C, D], [A], k=4) == 0.5


def test_reciprocal_rank_uses_the_first_hit() -> None:
    assert reciprocal_rank([C, D, B, A], [A, B]) == pytest.approx(1 / 3)
    assert reciprocal_rank([C], [A]) == 0.0


def test_same_file_with_other_page_is_not_a_hit() -> None:
    assert recall_at_k([Source(file="a", page=2)], [A], k=5) == 0.0


def test_percentile_is_a_measured_value() -> None:
    values = [float(v) for v in range(1, 21)]
    assert (percentile(values, 0.5), percentile(values, 0.95)) == (10.0, 19.0)


def test_results_are_never_overwritten(tmp_path: Path) -> None:
    results.write("x", {"metrics": {}}, folder=tmp_path)
    with pytest.raises(FileExistsError):
        results.write("x", {"metrics": {}}, folder=tmp_path)
