from typing import Any

import pytest

from app.agents.models import Run, Turn
from app.agents.system import KnowledgeSystem
from app.config import Settings
from app.sandbox.client import SandboxResult
from tests.fakes import FakeEntailment, FakeLLM, FakeRetriever, FakeSandbox, passage

HISTORY = [Turn(role="user", text="Hotel limit?"), Turn(role="assistant", text="R$ 420.")]
ANSWER = {
    "enough_evidence": True,
    "claims": [{"text": "R$ 130.", "passages": [1]}],
    "missing": "",
}
PROGRAM = {
    "enough_evidence": True,
    "inputs": [{"name": "meals", "value": 130, "passage": 1}],
    "code": "print(meals)",
    "missing": "",
}


async def ask(
    *outputs: dict[str, Any], history: list[Turn] | None = None, sure: float = 1.0
) -> tuple[Run, FakeRetriever, FakeLLM]:
    llm, retriever = FakeLLM(*outputs), FakeRetriever([passage(1, "Meals R$ 130")])
    sandbox = FakeSandbox(SandboxResult(status="ok", stdout="130", stderr=""))
    system = KnowledgeSystem(llm, retriever, sandbox, FakeEntailment(sure), Settings())
    return await system.ask("What about meals?", history or []), retriever, llm


async def test_follow_up_is_rewritten_before_the_search() -> None:
    full = "What is the meal limit per day in a capital city?"
    run, retriever, _ = await ask(
        {"question": full}, {"route": "retrieval"}, ANSWER, history=HISTORY
    )
    assert retriever.queries == [full]
    assert (run.question, run.full_question) == ("What about meals?", full)


async def test_question_without_history_needs_no_rewrite_call() -> None:
    run, retriever, llm = await ask({"route": "retrieval"}, ANSWER)
    assert retriever.queries == ["What about meals?"]
    assert [step for step, _ in llm.prompts] == ["route", "write_answer"]
    assert run.answer and run.answer.outcome == "answered"


async def test_code_route_runs_the_program() -> None:
    run, _, _ = await ask({"route": "code"}, PROGRAM, ANSWER)
    assert run.route == "code"
    assert run.answer and run.answer.calculation


async def test_out_of_scope_stops_without_a_search() -> None:
    run, retriever, _ = await ask({"route": "out_of_scope"})
    assert run.answer and run.answer.outcome == "not_enough_evidence"
    assert retriever.queries == []


async def test_unknown_route_is_rejected() -> None:
    with pytest.raises(ValueError, match="route"):
        await ask({"route": "sales"})


async def test_listener_sees_every_step_start_and_end() -> None:
    events: list[tuple[str, str]] = []

    async def listen(kind: str, name: str, _: dict[str, Any]) -> None:
        events.append((kind, name))

    llm = FakeLLM({"route": "retrieval"}, ANSWER)
    system = KnowledgeSystem(
        llm,
        FakeRetriever([passage(1, "Meals R$ 130")]),
        FakeSandbox(),
        FakeEntailment(),
        Settings(),
    )
    await system.ask("q", listener=listen)
    steps = ["rewrite", "route", "search", "write_answer", "check_claims"]
    assert events == [(kind, name) for name in steps for kind in ("start", "end")]


@pytest.mark.parametrize("sure", [0.9, 0.1])
async def test_unsupported_claim_stays_but_gets_a_warning(sure: float) -> None:
    run, _, _ = await ask({"route": "retrieval"}, ANSWER, sure=sure)
    assert run.answer
    claim = run.answer.claims[0]
    assert (claim.text, claim.supported) == ("R$ 130.", sure > 0.5)
    assert bool(claim.warning) == (sure < 0.5)
