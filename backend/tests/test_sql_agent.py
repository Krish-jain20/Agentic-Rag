from typing import Any

import pytest

from app.agents.models import Answer
from app.agents.recorder import Recorder
from app.agents.sql_agent import run_sql_agent
from app.agents.verifier import verify
from app.orders.database import OrdersUnavailable, QueryResult
from tests.fakes import FakeEntailment, FakeLLM, FakeOrders, passage

RULE = passage(1, "The share of late orders is at most 6%.", "policy.pdf")
ROWS = QueryResult(columns=["share_percent", "late"], rows=[[8.11, 7826]])


def query(sql: str = "SELECT 1", **changes: Any) -> dict[str, Any]:
    return {"can_answer": True, "sql": sql, "missing": ""} | changes


def final(*claims: tuple[str, list[int]]) -> dict[str, Any]:
    listed = [{"text": text, "passages": numbers} for text, numbers in claims]
    return {"enough_evidence": True, "claims": listed, "missing": ""}


async def ask(llm: FakeLLM, orders: FakeOrders, recorder: Recorder | None = None) -> Answer:
    return await run_sql_agent(
        llm, orders, "How many were late?", 2, recorder or Recorder("q"), [RULE]
    )


async def test_the_answer_shows_the_query_and_its_rows() -> None:
    llm = FakeLLM(query("SELECT late"), final(("7,826 orders were late.", [])))
    recorder = Recorder("q")
    answer = await ask(llm, FakeOrders(ROWS), recorder)
    assert answer.outcome == "answered"
    assert answer.claims[0].citations == []
    assert (answer.queries[0].sql, answer.queries[0].rows) == ("SELECT late", [[8.11, 7826]])
    assert [s.name for s in recorder.run.steps] == ["write_query", "run_query", "write_answer"]
    assert "CREATE TABLE orders" in llm.prompts[0][1] and "at most 6%" in llm.prompts[0][1]
    assert "8.11 | 7826" in llm.prompts[1][1]


async def test_the_error_goes_back_to_the_model() -> None:
    llm = FakeLLM(query("SELECT lat"), query("SELECT late"), final(("7,826 were late.", [])))
    orders = FakeOrders(QueryResult(error='column "lat" does not exist'), ROWS)
    answer = await ask(llm, orders)
    assert answer.queries[0].attempts == 2
    assert 'column "lat" does not exist' in llm.prompts[1][1]


async def test_gives_up_after_two_retries() -> None:
    bad = QueryResult(error="no")
    answer = await ask(FakeLLM(*[query()] * 3), FakeOrders(bad, bad, bad))
    assert answer.outcome == "not_enough_evidence"


async def test_a_question_the_tables_cannot_answer_runs_no_query() -> None:
    orders = FakeOrders()
    llm = FakeLLM(query("", can_answer=False, missing="The tables hold no refunds."))
    answer = await ask(llm, orders)
    assert (answer.outcome, answer.reason) == ("not_enough_evidence", "The tables hold no refunds.")
    assert orders.queries == []


async def test_no_orders_loaded_is_said_openly() -> None:
    answer = await ask(FakeLLM(query()), FakeOrders(OrdersUnavailable("x")))
    assert "not available" in answer.reason


async def test_a_claim_from_nowhere_is_rejected() -> None:
    llm = FakeLLM(query(), final(("Many orders were late.", [])))
    with pytest.raises(ValueError, match="neither the result nor a passage"):
        await ask(llm, FakeOrders(ROWS))


@pytest.mark.parametrize(
    ("text", "numbers", "supported"),
    [
        ("7,826 orders were late.", [], True),
        ("The share was 8.11%, above the target of 6%.", [1], True),
        ("7,827 orders were late, 8.11%.", [], False),  # one digit is wrong
        ("The share was 8.11%, above the target of 5%.", [1], False),
    ],
)
async def test_the_claim_check_reads_the_rows(
    text: str, numbers: list[int], supported: bool
) -> None:
    answer = await ask(FakeLLM(query(), final((text, numbers))), FakeOrders(ROWS))
    verdicts = await verify(FakeEntailment(0.0), 0.5, "How many were late?", answer, [RULE])
    assert verdicts[0].supported == supported


async def test_words_alone_from_the_result_are_not_confirmed() -> None:
    """No page can prove it, so the check must not crash and must not say yes."""
    rows = QueryResult(columns=["state"], rows=[["SP"]])
    answer = await ask(FakeLLM(query(), final(("Most orders came from SP.", []))), FakeOrders(rows))
    verdicts = await verify(FakeEntailment(1.0), 0.5, "q", answer, [])
    assert not verdicts[0].supported
