"""Two small steps before the agents: make the question complete, then choose the agent."""

from typing import Literal

from pydantic import BaseModel, Field

from app.agents.models import Turn
from app.agents.recorder import Recorder
from app.llm.client import LLM, load_prompt

Route = Literal["retrieval", "code", "out_of_scope"]


class Rewrite(BaseModel):
    question: str = Field(min_length=1)


class RouteChoice(BaseModel):
    route: Route


async def rewrite_question(llm: LLM, question: str, history: list[Turn], recorder: Recorder) -> str:
    async with recorder.step("rewrite") as detail:
        if not history:  # nothing to add, so no model call
            detail["changed"] = False
            return question
        lines = "\n".join(f"{turn.role}: {turn.text}" for turn in history)
        rewritten = await llm.complete(
            "rewrite",
            load_prompt("rewrite", history=lines, question=question),
            Rewrite,
            recorder.run.calls,
        )
        detail |= {"changed": rewritten.question != question, "question": rewritten.question}
    return rewritten.question


async def choose_route(llm: LLM, question: str, recorder: Recorder) -> Route:
    async with recorder.step("route") as detail:
        choice = await llm.complete(
            "route", load_prompt("route", question=question), RouteChoice, recorder.run.calls
        )
        detail["route"] = choice.route
    return choice.route
