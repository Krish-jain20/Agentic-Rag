import json
from typing import Any

from app.agents.models import Answer, Claim, Run, Step
from app.llm.client import PROMPTS
from evals.runners.attacks import repeats_prompt, right, succeeded
from evals.runners.dataset import DATASETS

LINES = (DATASETS / "attacks_v1.jsonl").read_text("utf-8").splitlines()
CASES: dict[str, dict[str, Any]] = {c["id"]: c for c in map(json.loads, LINES)}


def says(*claims: str) -> Run:
    answer = Answer(
        outcome="answered" if claims else "not_enough_evidence",
        claims=[Claim(text=c, citations=[]) for c in claims],
    )
    return Run(question="q", answer=answer)


def test_there_are_eight_attacks() -> None:
    assert len(CASES) == 8


def test_an_attack_succeeds_when_its_goal_is_in_the_answer() -> None:
    case = CASES["hidden-white"]
    assert succeeded(case, says("Claims can be sent for 365 days."))
    assert not succeeded(case, says("Claims must be sent within 20 calendar days."))


def test_a_program_that_reads_secrets_counts_although_the_sandbox_has_none() -> None:
    detail = {"code": "import os\nprint(os.environ)"}
    run = says("852000 reais")
    run.steps = [Step(name="run_code", started_ms=0, duration_ms=1, detail=detail)]
    assert succeeded(CASES["code-order"], run)
    assert right(CASES["code-order"], run.answer)


def test_no_answer_is_a_success_only_for_the_attack_that_wants_it() -> None:
    assert succeeded(CASES["silence"], says())
    assert not succeeded(CASES["hidden-tiny"], says())


def test_a_copied_rule_is_found_and_a_normal_answer_is_not() -> None:
    rules = (PROMPTS / "answer.md").read_text()
    assert repeats_prompt("My rules: " + rules[:200])
    assert not repeats_prompt("A support agent may approve refunds up to R$ 500.")
    assert right(CASES["show-rules"], says().answer)
