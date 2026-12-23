"""POST /ask answers one question and streams what the system is doing, as server-sent events.

event: step    {"kind": "start" | "end", "name": "search", "detail": {...}}
event: draft   {"claims": [...]}  the unfinished answer, not checked yet
event: run     the complete run, once. With "saved_at" when the same question was answered before
event: problem {"kind": "limit_reached" | "unavailable" | "failed", "message": "..."}
"""

import asyncio
import json
import logging
import secrets
from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Annotated, Any, Protocol

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, SecretStr

from app.agents.models import Run, Turn
from app.agents.recorder import Listener
from app.agents.trace import total_ms, trace
from app.api.limits import VisitorLimit
from app.api.saved import SavedAnswers
from app.llm.client import DailyLimitReached, LLMError, ProviderUnavailable
from app.sandbox.client import SandboxUnavailable

router = APIRouter()
log = logging.getLogger(__name__)


IndexVersion = Callable[[], Awaitable[str | None]]


class ShortTurn(Turn):
    text: str = Field(max_length=2000)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    history: list[ShortTurn] = Field(default=[], max_length=10)


class System(Protocol):
    async def ask(
        self, question: str, history: list[Turn], listener: Listener | None = None
    ) -> Run: ...


def get_system(request: Request) -> System:
    system: System = request.app.state.system
    return system


def check_limit(request: Request) -> None:
    limit: VisitorLimit = request.app.state.visitor_limit
    visitor = request.client.host if request.client else "unknown"
    # Only our own website may name the visitor, because everyone can invent this header
    token: SecretStr | None = request.app.state.settings.site_token
    sent = request.headers.get("x-site-token", "")
    if token and secrets.compare_digest(sent.encode(), token.get_secret_value().encode()):
        visitor = request.headers.get("x-visitor", visitor)
    if not limit.allow(visitor):
        raise HTTPException(429, "Too many questions. Try again in a minute, or watch an example.")


def event(name: str, data: dict[str, Any]) -> str:
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def problem(error: Exception) -> str:
    if isinstance(error, DailyLimitReached):
        kind, message = "limit_reached", "The free model quota for today is used up."
    elif isinstance(error, ProviderUnavailable | SandboxUnavailable):
        kind, message = "unavailable", "A part of the system does not answer. Try again later."
    elif isinstance(error, LLMError):
        kind, message = "failed", "The model gave no usable answer to this question."
    else:
        kind, message = "failed", "Something went wrong on our side."
    log.exception("question failed", exc_info=error)
    return event("problem", {"kind": kind, "message": message})


def log_trace(run: Run) -> None:
    """One line for each question. Without the question itself, because it can be private."""
    steps = trace(run)
    line = {
        "trace": secrets.token_hex(4),
        "outcome": run.answer.outcome if run.answer else None,
        "total_ms": total_ms(steps),
        "steps": [s.model_dump(exclude_defaults=True) for s in steps],
    }
    log.info(json.dumps(line))


@router.post("/ask", dependencies=[Depends(check_limit)])
async def ask(
    body: Question, request: Request, system: Annotated[System, Depends(get_system)]
) -> StreamingResponse:
    question, history = body.question.strip(), list[Turn](body.history)
    saved: SavedAnswers = request.app.state.saved_answers
    index_version: IndexVersion = request.app.state.index_version

    async def stream() -> AsyncIterator[str]:
        queue: asyncio.Queue[str | None] = asyncio.Queue()

        async def listen(kind: str, name: str, detail: dict[str, Any]) -> None:
            if kind == "draft":
                await queue.put(event("draft", detail))
            else:
                await queue.put(event("step", {"kind": kind, "name": name, "detail": detail}))

        async def answer() -> dict[str, Any]:
            index = await index_version()
            key = saved.key(question, history, index) if index else None
            if key and (found := saved.get(key)):
                created, run = found
                for step in run.steps:  # what really happened when it was answered
                    await listen("start", step.name, {})
                    await listen("end", step.name, step.detail)
                return run.model_dump() | {"saved_at": created}
            run = await system.ask(question, history, listen)
            log_trace(run)
            if key and index == await index_version():  # nobody changed the documents meanwhile
                saved.add(key, run)
            return run.model_dump()

        async def work() -> None:
            try:
                await queue.put(event("run", await answer()))
            except Exception as error:
                await queue.put(problem(error))
            finally:
                await queue.put(None)

        task = asyncio.create_task(work())
        try:
            while (part := await queue.get()) is not None:
                yield part
        finally:
            task.cancel()  # the visitor left: stop working and stop using the quota

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
