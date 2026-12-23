from typing import Any

import pytest

from app.agents.models import Run, Turn
from app.agents.system import KnowledgeSystem
from app.config import Settings
from app.orders.database import QueryResult
from app.sandbox.client import SandboxResult
from tests.fakes import FakeEntailment, FakeLLM, FakeOrders, FakeRetriever, FakeSandbox, passage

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


def plan(*agents: str) -> dict[str, Any]:
    return {"steps": [{"agent": a, "question": f"part {n}"} for n, a in enumerate(agents, 1)]}


async def ask(
    *outputs: dict[str, Any], history: list[Turn] | None = None, sure: float = 1.0
) -> tuple[Run, FakeRetriever, FakeLLM]:
    llm, retriever = FakeLLM(*outputs), FakeRetriever([passage(1, "Meals R$ 130")])
    sandbox = FakeSandbox(SandboxResult(status="ok", stdout="130", stderr=""))
    orders = FakeOrders(QueryResult(columns=["days"], rows=[[13.0]]))
    system = KnowledgeSystem(llm, retriever, sandbox, FakeEntailment(sure), orders, Settings())
    return await system.ask("What about meals?", history or []), retriever, llm


async def test_follow_up_is_rewritten_before_the_search() -> None:
    full = "What is the meal limit per day in a capital city?"
    run, retriever, _ = await ask({"question": full}, plan("retrieval"), ANSWER, history=HISTORY)
    assert retriever.queries == [full]
    assert (run.question, run.full_question) == ("What about meals?", full)


async def test_question_without_history_needs_no_rewrite_call() -> None:
    run, retriever, llm = await ask(plan("retrieval"), ANSWER)
    assert retriever.queries == ["What about meals?"]
    assert [step for step, _ in llm.prompts] == ["plan", "write_answer"]
    assert run.answer and run.answer.outcome == "answered"


async def test_code_route_runs_the_program() -> None:
    run, _, _ = await ask(plan("code"), PROGRAM, ANSWER)
    assert run.route == "code"
    assert run.answer and run.answer.calculation


async def test_out_of_scope_stops_without_a_search() -> None:
    run, retriever, _ = await ask(plan())
    assert run.answer and run.answer.outcome == "not_enough_evidence"
    assert retriever.queries == []


async def test_unknown_agent_is_rejected() -> None:
    with pytest.raises(ValueError, match="agent"):
        await ask(plan("sales"))


async def test_listener_sees_every_step_start_and_end() -> None:
    events: list[tuple[str, str]] = []

    async def listen(kind: str, name: str, _: dict[str, Any]) -> None:
        events.append((kind, name))

    llm = FakeLLM(plan("retrieval"), ANSWER)
    system = KnowledgeSystem(
        llm,
        FakeRetriever([passage(1, "Meals R$ 130")]),
        FakeSandbox(),
        FakeEntailment(),
        FakeOrders(),
        Settings(),
    )
    await system.ask("q", listener=listen)
    steps = ["rewrite", "plan", "search", "write_answer", "check_claims"]
    assert events == [(kind, name) for name in steps for kind in ("start", "end")]


@pytest.mark.parametrize("sure", [0.9, 0.1])
async def test_unsupported_claim_stays_but_gets_a_warning(sure: float) -> None:
    own_words = ANSWER | {"claims": [{"text": "At most R$ 130.", "passages": [1]}]}
    run, _, _ = await ask(plan("retrieval"), own_words, sure=sure)
    assert run.answer
    claim = run.answer.claims[0]
    assert (claim.text, claim.supported) == ("At most R$ 130.", sure > 0.5)
    assert bool(claim.warning) == (sure < 0.5)


async def test_single_step_keeps_the_whole_question() -> None:
    _, retriever, _ = await ask(plan("retrieval"), ANSWER)
    assert retriever.queries == ["What about meals?"]  # not the "part 1" of the plan


async def test_two_agents_answer_one_question_together() -> None:
    second = ANSWER | {"claims": [{"text": "It is 130 in total.", "passages": [1]}]}
    run, retriever, llm = await ask(plan("retrieval", "code"), ANSWER, PROGRAM, second)
    assert retriever.queries == ["part 1", "part 2"]
    assert run.route == "code+retrieval"
    assert run.answer and run.answer.calculation
    assert [c.text for c in run.answer.claims] == ["R$ 130.", "It is 130 in total."]
    assert len(run.passages) == 1  # found twice, kept once
    assert len(llm.prompts) == 4


async def test_part_without_proof_is_named_and_the_rest_is_answered() -> None:
    lacking = {"enough_evidence": False, "claims": [], "missing": "No rule for taxis."}
    run, _, _ = await ask(plan("retrieval", "retrieval"), ANSWER, lacking, {"query": "taxi"})
    assert run.answer
    assert (run.answer.outcome, run.answer.reason) == ("answered", "No rule for taxis.")
    assert len(run.answer.claims) == 1


async def test_more_than_five_steps_are_rejected() -> None:
    with pytest.raises(ValueError, match="too many"):
        await ask(plan(*["retrieval"] * 6))


async def test_five_steps_fit_into_the_graph() -> None:
    run, _, _ = await ask(plan(*["retrieval"] * 5), *[ANSWER] * 5)
    assert run.answer and run.answer.outcome == "answered"


async def test_fact_that_two_steps_repeat_is_shown_once() -> None:
    def claims(*texts: str) -> dict[str, Any]:
        return ANSWER | {"claims": [{"text": t, "passages": [1]} for t in texts]}

    first = claims("The meal limit per day is R$ 130.")
    second = claims("The daily meal limit is R$ 130.", "The hotel limit per day is R$ 420.")
    run, _, _ = await ask(plan("retrieval", "retrieval"), first, second)
    assert run.answer
    assert [c.text for c in run.answer.claims] == [
        "The meal limit per day is R$ 130.",
        "The hotel limit per day is R$ 420.",
    ]


async def test_the_sql_agent_gets_the_definition_that_was_found_before() -> None:
    query = {"can_answer": True, "sql": "SELECT 13.0 AS days", "missing": ""}
    final = {
        "enough_evidence": True,
        "claims": [{"text": "13 days, the limit is R$ 130.", "passages": [1]}],
        "missing": "",
    }
    run, _, llm = await ask(plan("retrieval", "sql"), ANSWER, query, final)
    assert run.route == "retrieval+sql"
    assert "Meals R$ 130" in dict(llm.prompts)["write_query"]
    assert run.answer and run.answer.queries[0].rows == [[13.0]]
    assert all(c.supported for c in run.answer.claims)
