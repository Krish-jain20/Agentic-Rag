"""Records what happens while a question is answered."""

import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Any, Literal

from app.agents.evidence import draft_claims
from app.agents.models import Run, Step
from app.llm.client import OnText

# Called when a step starts, when there is more of a draft, and when the step ends.
# The API uses it to send live events
Listener = Callable[[Literal["start", "draft", "end"], str, dict[str, Any]], Awaitable[None]]


class Recorder:
    def __init__(self, question: str, listener: Listener | None = None) -> None:
        self.run = Run(question=question)
        self._zero = time.perf_counter()
        self._listener = listener

    def _now_ms(self) -> float:
        return round((time.perf_counter() - self._zero) * 1000, 1)

    def show_draft(self, name: str, detail: dict[str, Any]) -> OnText:
        """For the model's unfinished answer: passes on new words as soon as they are there."""
        last: list[str] = []

        async def on_text(unfinished: str) -> None:
            nonlocal last
            claims = draft_claims(unfinished)
            if claims == last:
                return
            last = claims
            detail.setdefault("first_words_ms", self._now_ms())
            if self._listener:
                await self._listener("draft", name, {"claims": claims})

        return on_text

    @asynccontextmanager
    async def step(self, name: str) -> AsyncIterator[dict[str, Any]]:
        """Use as `async with recorder.step("search") as detail:` and fill `detail`."""
        detail: dict[str, Any] = {}
        started = self._now_ms()
        if self._listener:
            await self._listener("start", name, detail)
        try:
            yield detail
        except Exception as error:
            detail["error"] = type(error).__name__
            raise
        finally:
            ended = self._now_ms()
            self.run.steps.append(
                Step(
                    name=name,
                    started_ms=started,
                    duration_ms=round(ended - started, 1),
                    detail=detail,
                )
            )
            if self._listener:
                await self._listener("end", name, detail)
