import pytest

from app.agents.models import Answer, Claim
from evals.runners.dataset import load
from evals.runners.grading import grade

CASES = {c.id: c for c in load()}


def answered(text: str) -> Answer:
    return Answer(outcome="answered", claims=[Claim(text=text, citations=[])])


REFUSED = Answer(outcome="not_enough_evidence", reason="Not in the documents.")


@pytest.mark.parametrize(
    ("case_id", "answer", "correct"),
    [
        ("calc-01", answered("R$ 161.50 per order"), True),
        ("calc-01", answered("It was 161.5"), True),
        ("calc-01", answered("R$ 163.10 per order"), False),
        ("calc-03", answered("R$ 1,625,000"), True),
        ("fact-02", answered("A 5% bonus"), False),  # the 18 months are missing
        ("fact-05", answered("A team lead"), True),
        ("fact-05", answered("The Finance duty manager"), False),
        ("calc-04", answered("It rose by 6.64%"), False),  # right number, wrong direction
        ("fact-01", REFUSED, False),
        ("none-01", REFUSED, True),
        ("none-01", answered("Maria Souza"), False),
    ],
)
def test_grade(case_id: str, answer: Answer, correct: bool) -> None:
    assert grade(CASES[case_id], answer)["correct"] is correct


def test_every_expected_answer_passes_its_own_check() -> None:
    for case in CASES.values():
        if case.expected_behaviour == "answer":
            assert grade(case, answered(case.expected_answer))["missing"] == [], case.id
