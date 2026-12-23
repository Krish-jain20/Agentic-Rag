from typing import Any

import pytest

from evals.runners.gate import lost_pages, problems

OLD = {"questions": 28, "recall_at_5": 0.95, "mrr": 0.87}
ALLOWED = {"recall_at_5": 0.02, "mrr": 0.03}


@pytest.mark.parametrize(
    ("change", "stopped"),
    [
        ({}, False),
        ({"recall_at_5": 1.0}, False),
        ({"mrr": 0.85}, False),  # inside the allowed drop
        ({"recall_at_5": 0.91}, True),  # one question of 28 lost its page
        ({"mrr": 0.80}, True),
        ({"questions": 27, "recall_at_5": 1.0}, True),  # nobody may leave out a hard question
    ],
)
def test_what_is_stopped(change: dict[str, Any], stopped: bool) -> None:
    assert bool(problems(OLD, OLD | change, ALLOWED)) == stopped


def test_the_lost_questions_are_named() -> None:
    old = [{"id": "a", "recall_at_5": 1.0}, {"id": "b", "recall_at_5": 0.5}]
    new = [
        {"id": "a", "question": "A?", "recall_at_5": 0.5},
        {"id": "b", "question": "B?", "recall_at_5": 1.0},
    ]
    assert lost_pages(old, new) == ["a: A?"]
