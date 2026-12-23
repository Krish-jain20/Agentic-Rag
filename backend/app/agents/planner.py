"""Two small steps before the agents: make the question complete, then plan who does what."""

from typing import Literal

from pydantic import BaseModel, Field

from app.agents.guard import gives_orders, quote
from app.agents.models import Answer, Claim, CodeResult, Turn
from app.agents.recorder import Recorder
from app.agents.verifier import numbers, words
from app.llm.client import LLM, load_prompt

MAX_PLAN_STEPS = 5


class Rewrite(BaseModel):
    question: str = Field(min_length=1)


class PlanStep(BaseModel):
    agent: Literal["retrieval", "code", "sql"]
    question: str = Field(min_length=1, description="Complete, can be understood alone")


class Plan(BaseModel):
    steps: list[PlanStep] = Field(description="Empty when the question is out of scope")

    @property
    def route(self) -> str:
        """Which agents take part, for example "code+retrieval"."""
        return "+".join(sorted({s.agent for s in self.steps})) or "out_of_scope"


def check_plan(plan: Plan) -> None:
    if len(plan.steps) > MAX_PLAN_STEPS:
        raise ValueError(f"{len(plan.steps)} steps are too many; use at most {MAX_PLAN_STEPS}")


async def rewrite_question(llm: LLM, question: str, history: list[Turn], recorder: Recorder) -> str:
    async with recorder.step("rewrite") as detail:
        # A message that gives orders is left out. A visitor can send any text as "our" answer
        left_out = [turn for turn in history if gives_orders(turn.text)]
        history = [turn for turn in history if turn not in left_out]
        if left_out:
            detail["left_out"] = len(left_out)
        if not history:  # nothing to add, so no model call
            detail["changed"] = False
            return question
        lines = "\n".join(f"{turn.role}: {quote(turn.text)}" for turn in history)
        rewritten = await llm.complete(
            "rewrite",
            load_prompt("rewrite", history=lines, question=question),
            Rewrite,
            recorder.run.calls,
        )
        detail |= {"changed": rewritten.question != question, "question": rewritten.question}
    return rewritten.question


async def make_plan(llm: LLM, question: str, recorder: Recorder) -> Plan:
    async with recorder.step("plan") as detail:
        plan = await llm.complete(
            "plan",
            load_prompt("plan", question=question),
            Plan,
            recorder.run.calls,
            check=check_plan,
        )
        if len(plan.steps) == 1:  # the model may shorten it, and a lost word is a lost condition
            plan.steps[0].question = question
        detail["steps"] = [s.model_dump() for s in plan.steps]
    return plan


def same_fact(one: Claim, other: Claim) -> bool:
    """Two steps often state one fact in other words: same numbers and mostly the same words."""
    a, b = words(one.text), words(other.text)
    return numbers(one.text) == numbers(other.text) and len(a & b) >= 0.6 * min(len(a), len(b))


def combine(answers: list[Answer]) -> Answer:
    """One answer from all steps, without another model call. A part without proof is named."""
    if len(answers) == 1:
        return answers[0]
    missing = " ".join(a.reason for a in answers if a.outcome != "answered")
    claims: list[Claim] = []
    for claim in (c for a in answers for c in a.claims):
        if not any(same_fact(claim, earlier) for earlier in claims):
            claims.append(claim)
    if not claims:
        return Answer(outcome="not_enough_evidence", reason=missing)
    done = [a.calculation for a in answers if a.calculation]
    calculation = CodeResult(
        code="\n".join(c.code for c in done),
        output="\n".join(c.output for c in done),
        attempts=max(c.attempts for c in done),
        inputs=[i for c in done for i in c.inputs],
    ) if done else None  # fmt: skip
    return Answer(
        outcome="answered",
        claims=claims,
        reason=missing,
        calculation=calculation,
        queries=[q for a in answers for q in a.queries],
    )
