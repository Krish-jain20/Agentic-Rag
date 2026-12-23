"""Answers questions that need a calculation.

1. The model picks the input values from the passages and writes a small program.
2. Code checks that every input value really stands in the passage it names.
3. The program runs in the sandbox. After an error the model gets the message and tries again.
4. The model writes the answer from the passages and the printed result.
"""

import re
from collections.abc import Sequence

from pydantic import BaseModel, Field

from app.agents.evidence import DraftAnswer, check_citations, number_passages, to_answer
from app.agents.evidence import check_draft as check_answer
from app.agents.guard import check_code
from app.agents.models import Answer, CodeInput, CodeResult
from app.agents.recorder import Recorder
from app.agents.retrieval_agent import find_passages, search_again
from app.llm.client import LLM, load_prompt
from app.retrieval.store import Passage, Retriever
from app.sandbox.client import Sandbox


class DraftInput(BaseModel):
    name: str = Field(description="Python variable name")
    value: float
    passage: int = Field(description="Number of the passage that contains this value")


class DraftProgram(BaseModel):
    enough_evidence: bool = Field(description="False when an input value is missing")
    inputs: list[DraftInput]
    code: str = Field(description="Uses the input names, prints labelled results")
    missing: str = Field(description="One sentence: which value the passages lack. Else empty")


class MissingValue(str):
    """The passages lack a value. Another search may bring it, another program cannot."""


NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def check_program(program: DraftProgram, passages: list[Passage]) -> None:
    if not program.enough_evidence:
        return
    if not program.inputs or not program.code.strip():
        raise ValueError("inputs and code are needed when there is enough evidence")
    check_citations([i.passage for i in program.inputs], passages)
    check_code(program.code)
    for item in program.inputs:
        if not item.name.isidentifier():
            raise ValueError(f"{item.name!r} is not a Python variable name")
        text = passages[item.passage - 1].text
        if item.value not in {float(n.replace(",", "")) for n in NUMBER.findall(text)}:
            raise ValueError(f"{item.name} = {item.value} is not written in passage {item.passage}")


def full_program(program: DraftProgram) -> str:
    """The checked inputs are written by us, so the code cannot use other values for them."""
    values = [
        f"{i.name} = {int(i.value) if i.value.is_integer() else i.value}" for i in program.inputs
    ]
    return "\n".join([*values, "", program.code.strip(), ""])


async def calculate(
    llm: LLM,
    sandbox: Sandbox,
    question: str,
    passages: list[Passage],
    recorder: Recorder,
    retries: int,
) -> CodeResult | str:
    """The result, or a sentence that says why there is none."""
    failed = ""
    for attempt in range(1, retries + 2):
        async with recorder.step("write_code") as detail:
            program = await llm.complete(
                "write_code",
                load_prompt(
                    "code",
                    question=question,
                    passages=number_passages(passages),
                    failed_attempt=failed,
                ),
                DraftProgram,
                recorder.run.calls,
                check=lambda p: check_program(p, passages),
            )
            detail["enough_evidence"] = program.enough_evidence
        if not program.enough_evidence:
            return MissingValue(program.missing or "A value for the calculation is missing.")

        code = full_program(program)
        async with recorder.step("run_code") as detail:
            result = await sandbox.run(code)
            detail |= {"attempt": attempt, "code": code, **result.model_dump()}
        if result.status == "ok" and result.stdout.strip():
            return CodeResult(
                code=code,
                output=result.stdout.strip(),
                attempts=attempt,
                inputs=[
                    CodeInput(
                        name=i.name, value=i.value,
                        file=passages[i.passage - 1].file, page=passages[i.passage - 1].page,
                    )
                    for i in program.inputs
                ],
            )  # fmt: skip
        problem = result.stderr[-800:] or f"The program ended with '{result.status}', no output"
        failed = (
            f"\nYour last program failed.\n<program>\n{code}</program>\n"
            f"<error>\n{problem}\n</error>\n"
        )
    return "The calculation failed, so there is no reliable result."


async def run_code_agent(
    llm: LLM,
    retriever: Retriever,
    sandbox: Sandbox,
    question: str,
    k: int,
    retries: int,
    recorder: Recorder,
    known: Sequence[Passage] = (),
    retry_search: bool = False,
) -> Answer:
    passages = await find_passages(retriever, question, k, recorder, known)
    if not passages:
        return Answer(outcome="not_enough_evidence", reason="No passage was found.")
    result = await calculate(llm, sandbox, question, passages, recorder, retries)
    if isinstance(result, MissingValue) and retry_search:
        more = await search_again(llm, retriever, question, result, passages, k, recorder)
        if more:
            passages = more
            result = await calculate(llm, sandbox, question, passages, recorder, retries)
    if isinstance(result, str):
        return Answer(outcome="not_enough_evidence", reason=result)
    async with recorder.step("write_answer") as detail:
        draft = await llm.complete(
            "write_answer",
            load_prompt(
                "answer_with_result",
                question=question,
                passages=number_passages(passages),
                code=result.code,
                output=result.output,
            ),
            DraftAnswer,
            recorder.run.calls,
            check=lambda d: check_answer(d, passages),
        )
        answer = to_answer(draft, passages)
        answer.calculation = result
        detail["outcome"] = answer.outcome
    return answer
