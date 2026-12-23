import pytest

from app.agents.recorder import Recorder
from app.agents.retrieval_agent import run_retrieval_agent
from tests.fakes import FakeLLM, FakeRetriever, passage

PASSAGES = [passage(1, "Returns take 30 days."), passage(2, "Lamps are fragile.")]


def draft(text: str, *numbers: int) -> dict[str, object]:
    claims = [{"text": text, "passages": list(numbers)}]
    return {"enough_evidence": True, "claims": claims, "missing": ""}


async def test_answer_cites_file_and_page() -> None:
    llm, recorder = FakeLLM(draft("30 days.", 1)), Recorder("How long?")
    answer = await run_retrieval_agent(llm, FakeRetriever(PASSAGES), "How long?", 5, recorder)
    assert answer.outcome == "answered"
    assert (answer.claims[0].citations[0].file, answer.claims[0].citations[0].page) == ("a.pdf", 1)
    assert [s.name for s in recorder.run.steps] == ["search", "write_answer"]
    assert recorder.run.passages == PASSAGES
    assert "Returns take 30 days." in llm.prompts[0][1]


async def test_abstains_when_the_model_finds_no_evidence() -> None:
    llm = FakeLLM({"enough_evidence": False, "claims": [], "missing": "No rule about cars."})
    answer = await run_retrieval_agent(llm, FakeRetriever(PASSAGES), "Cars?", 5, Recorder("Cars?"))
    assert (answer.outcome, answer.text) == ("not_enough_evidence", "No rule about cars.")


async def test_abstains_without_an_llm_call_when_nothing_is_found() -> None:
    llm = FakeLLM()
    answer = await run_retrieval_agent(llm, FakeRetriever([]), "x", 5, Recorder("x"))
    assert answer.outcome == "not_enough_evidence"
    assert llm.prompts == []


@pytest.mark.parametrize("numbers", [(), (3,), (0,)])
async def test_missing_or_invented_citations_are_rejected(numbers: tuple[int, ...]) -> None:
    llm = FakeLLM(draft("30 days.", *numbers))
    recorder = Recorder("How long?")
    with pytest.raises(ValueError, match="passage"):
        await run_retrieval_agent(llm, FakeRetriever(PASSAGES), "How long?", 5, recorder)
    assert recorder.run.steps[-1].detail["error"] == "ValueError"
