from typing import Any

import pytest

from app.agents.code_agent import run_code_agent
from app.agents.models import Answer
from app.agents.recorder import Recorder
from app.retrieval.store import Passage
from app.sandbox.client import SandboxResult
from tests.fakes import FakeLLM, FakeRetriever, FakeSandbox, passage

PASSAGES = [passage(1, "Kitchen 8,265 R$ 1,334,777"), passage(2, "Garden 10 R$ 5.5")]
OK = SandboxResult(status="ok", stdout="average = 161.50\n", stderr="")
CRASH = SandboxResult(status="error", stdout="", stderr="NameError: name 'x' is not defined")
FINAL = {
    "enough_evidence": True,
    "claims": [{"text": "R$ 161.50", "passages": [1]}],
    "missing": "",
}


def program(value: float = 8265, **changes: Any) -> dict[str, Any]:
    inputs = [{"name": "orders", "value": value, "passage": 1}]
    base = {"enough_evidence": True, "inputs": inputs, "code": "print(orders)", "missing": ""}
    return base | changes


async def ask(llm: FakeLLM, sandbox: FakeSandbox, recorder: Recorder | None = None) -> Answer:
    recorder = recorder or Recorder("q")
    return await run_code_agent(llm, FakeRetriever(PASSAGES), sandbox, "q", 5, 2, recorder)


async def test_result_comes_from_the_program_and_shows_its_sources() -> None:
    sandbox, recorder = FakeSandbox(OK), Recorder("q")
    answer = await ask(FakeLLM(program(), FINAL), sandbox, recorder)
    assert answer.outcome == "answered" and answer.calculation
    assert answer.calculation.output == "average = 161.50"
    assert (answer.calculation.inputs[0].file, answer.calculation.inputs[0].page) == ("a.pdf", 1)
    assert sandbox.programs[0].startswith("orders = 8265\n")
    names = [s.name for s in recorder.run.steps]
    assert names == ["search", "write_code", "run_code", "write_answer"]


async def test_error_message_goes_back_to_the_model() -> None:
    llm = FakeLLM(program(code="print(x)"), program(), FINAL)
    answer = await ask(llm, FakeSandbox(CRASH, OK))
    assert answer.calculation and answer.calculation.attempts == 2
    assert "NameError" in llm.prompts[1][1]


async def test_gives_up_after_two_retries_instead_of_guessing() -> None:
    answer = await ask(FakeLLM(*[program()] * 3), FakeSandbox(CRASH, CRASH, CRASH))
    assert answer.outcome == "not_enough_evidence"
    assert "failed" in answer.reason


async def test_value_that_is_not_in_the_passage_is_rejected() -> None:
    sandbox = FakeSandbox()
    with pytest.raises(ValueError, match="not written in passage"):
        await ask(FakeLLM(program(value=9999)), sandbox)
    assert sandbox.programs == []


async def test_missing_value_runs_no_code() -> None:
    llm = FakeLLM(program(enough_evidence=False, inputs=[], code="", missing="No July numbers."))
    sandbox = FakeSandbox()
    answer = await ask(llm, sandbox)
    assert (answer.outcome, answer.reason) == ("not_enough_evidence", "No July numbers.")
    assert sandbox.programs == []


async def test_missing_value_is_searched_once_more_but_a_crash_is_not() -> None:
    class TwoSearches(FakeRetriever):
        async def search(self, query: str, k: int) -> list[Passage]:
            self.queries.append(query)
            return [self.passages[2 - len(self.queries)]]  # first the garden, then the kitchen

    lacking = program(enough_evidence=False, inputs=[], code="", missing="Kitchen orders.")
    found = program()
    found["inputs"][0]["passage"] = 2
    llm, retriever = FakeLLM(lacking, {"query": "kitchen"}, found, FINAL), TwoSearches(PASSAGES)
    answer = await run_code_agent(
        llm, retriever, FakeSandbox(OK), "q", 5, 2, Recorder("q"), retry_search=True
    )
    assert answer.calculation and answer.calculation.inputs[0].page == 1
    assert retriever.queries == ["q", "kitchen"]

    llm, retriever = FakeLLM(*[program()] * 3), TwoSearches(PASSAGES[::-1])
    crashing = FakeSandbox(CRASH, CRASH, CRASH)
    await run_code_agent(llm, retriever, crashing, "q", 5, 2, Recorder("q"), retry_search=True)
    assert retriever.queries == ["q"]
