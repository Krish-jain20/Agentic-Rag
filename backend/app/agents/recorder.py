"""Records what happens while a question is answered."""

import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Any, Literal

from app.agents.models import Run, Step

# Called when a step starts and when it ends. The API uses it to send live events
Listener = Callable[[Literal["start", "end"], str, dict[str, Any]], Awaitable[None]]


class Recorder:
    def __init__(self, question: str, listener: Listener | None = None) -> None:
        self.run = Run(question=question)
        self._zero = time.perf_counter()
        self._listener = listener

    def _now_ms(self) -> float:
        return round((time.perf_counter() - self._zero) * 1000, 1)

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
