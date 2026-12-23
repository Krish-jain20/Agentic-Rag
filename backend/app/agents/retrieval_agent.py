"""Finds passages and answers only from them, with file and page for every claim."""

from collections.abc import Sequence

from pydantic import BaseModel, Field

from app.agents.evidence import DraftAnswer, check_draft, number_passages, to_answer
from app.agents.models import Answer
from app.agents.recorder import Recorder
from app.llm.client import LLM, load_prompt
from app.retrieval.store import Passage, Retriever


class BetterQuery(BaseModel):
    query: str = Field(min_length=1, description="One search query, not a list")


def add_new(known: Sequence[Passage], found: Sequence[Passage]) -> list[Passage]:
    seen = {p.chunk_id for p in known}
    return [*known, *(p for p in found if p.chunk_id not in seen)]


async def find_passages(
    retriever: Retriever,
    question: str,
    k: int,
    recorder: Recorder,
    known: Sequence[Passage] = (),
) -> list[Passage]:
    """The passages that earlier steps cited, then the new ones."""
    async with recorder.step("search") as detail:
        found = await retriever.search(question, k)
        detail["query"] = question
        detail["passages"] = [p.model_dump() for p in found]
    recorder.run.passages = add_new(recorder.run.passages, found)
    return add_new(known, found)


async def search_again(
    llm: LLM,
    retriever: Retriever,
    question: str,
    missing: str,
    known: list[Passage],
    k: int,
    recorder: Recorder,
) -> list[Passage] | None:
    """Corrective search: a new query for the missing part. None when it brings nothing new."""
    async with recorder.step("better_query") as detail:
        found = "\n".join(dict.fromkeys(f"{p.file}, page {p.page}" for p in known))
        better = await llm.complete(
            "better_query",
            load_prompt("search_again", question=question, missing=missing, found=found),
            BetterQuery,
            recorder.run.calls,
        )
        detail |= {"missing": missing, "query": better.query}
    passages = await find_passages(retriever, better.query, k, recorder, known)
    return passages if len(passages) > len(known) else None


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
            on_text=recorder.show_draft("write_answer", detail),
        )
        answer = to_answer(draft, passages)
        detail["outcome"] = answer.outcome
    return answer


async def run_retrieval_agent(
    llm: LLM,
    retriever: Retriever,
    question: str,
    k: int,
    recorder: Recorder,
    known: Sequence[Passage] = (),
    retry_search: bool = False,
) -> Answer:
    passages = await find_passages(retriever, question, k, recorder, known)
    if not passages:
        return Answer(outcome="not_enough_evidence", reason="No passage was found.")
    answer = await answer_from_passages(llm, question, passages, recorder)
    if answer.outcome == "answered" or not retry_search:
        return answer
    more = await search_again(llm, retriever, question, answer.reason, passages, k, recorder)
    return await answer_from_passages(llm, question, more, recorder) if more else answer
