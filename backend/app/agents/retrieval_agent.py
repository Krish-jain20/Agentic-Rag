"""Finds passages and answers only from them, with file and page for every claim."""

from app.agents.evidence import DraftAnswer, check_draft, number_passages, to_answer
from app.agents.models import Answer
from app.agents.recorder import Recorder
from app.llm.client import LLM, load_prompt
from app.retrieval.store import Passage, Retriever


async def find_passages(
    retriever: Retriever, question: str, k: int, recorder: Recorder
) -> list[Passage]:
    async with recorder.step("search") as detail:
        passages = await retriever.search(question, k)
        detail["query"] = question
        detail["passages"] = [p.model_dump() for p in passages]
    recorder.run.passages = passages
    return passages


async def answer_from_passages(
    llm: LLM, question: str, passages: list[Passage], recorder: Recorder
) -> Answer:
    async with recorder.step("write_answer") as detail:
        draft = await llm.complete(
            "write_answer",
            load_prompt("answer", question=question, passages=number_passages(passages)),
            DraftAnswer,
            recorder.run.calls,
            check=lambda d: check_draft(d, passages),
        )
        answer = to_answer(draft, passages)
        detail["outcome"] = answer.outcome
    return answer


async def run_retrieval_agent(
    llm: LLM, retriever: Retriever, question: str, k: int, recorder: Recorder
) -> Answer:
    passages = await find_passages(retriever, question, k, recorder)
    if not passages:
        return Answer(outcome="not_enough_evidence", reason="No passage was found.")
    return await answer_from_passages(llm, question, passages, recorder)
