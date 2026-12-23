"""The only place that talks to a language model.

`complete` sends a prompt and returns a checked Pydantic object. It handles the cache, the free-tier
limits, the timeout, one retry, the backup model and the log. Change LLM_MODEL to use another
provider.
"""

import asyncio
import hashlib
import json
import logging
import time
from collections import deque
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple, Protocol

import litellm
import openai  # LiteLLM's errors are subclasses of these
from pydantic import BaseModel, ValidationError

from app.config import Settings

litellm.suppress_debug_info = True  # its hints hide our own error message

logger = logging.getLogger(__name__)

PROMPTS = Path(__file__).parent / "prompts"

# Problems that may go away on their own
TEMPORARY = (
    litellm.exceptions.Timeout,
    litellm.exceptions.RateLimitError,
    litellm.exceptions.APIConnectionError,
    litellm.exceptions.InternalServerError,
    litellm.exceptions.ServiceUnavailableError,
    litellm.exceptions.BadGatewayError,
)


class LLMError(Exception):
    """The model could not give a usable answer."""


class ProviderUnavailable(LLMError):
    """The provider cannot be reached or refuses us. Says nothing about the question."""


class DailyLimitReached(ProviderUnavailable):
    """No calls left today. Save progress and continue tomorrow."""


class OwnLimitReached(DailyLimitReached):
    """Our own budget for today is used up."""


class Try(BaseModel):
    """One request to one model."""

    model: str
    problem: str = ""  # empty: it answered
    latency_ms: float


class LLMCall(BaseModel):
    step: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    waited_ms: float = 0  # time in our own free-tier queue, not part of the system's speed
    retries: int
    retry_reasons: list[str] = []
    tries: list[Try] = []  # empty in runs from before the backup model (U7)
    cached: bool


# Gets everything the model has written so far. After a failed try it starts from the beginning
OnText = Callable[[str], Awaitable[None]]


class Reply(NamedTuple):
    text: str
    input_tokens: int
    output_tokens: int


class LLM(Protocol):
    async def complete[T: BaseModel](
        self,
        step: str,
        prompt: str,
        output: type[T],
        log: list[LLMCall],
        check: Callable[[T], None] | None = None,
        on_text: OnText | None = None,
    ) -> T: ...


def load_prompt(name: str, **values: str) -> str:
    """Fill a prompt file in one pass, so text from a document can never fill a later field."""
    parts = (PROMPTS / f"{name}.md").read_text(encoding="utf-8").split("{{")
    filled = [parts[0]]
    for part in parts[1:]:
        key, _, rest = part.partition("}}")
        filled += [values[key], rest]
    return "".join(filled)


class CallCounter:
    """Counts real calls per day in a file, so the limit also holds after a restart."""

    def __init__(self, path: Path, per_day: int) -> None:
        self._path = path
        self._per_day = per_day

    def _read(self) -> dict[str, int]:
        return json.loads(self._path.read_text()) if self._path.exists() else {}

    def today(self) -> int:
        return self._read().get(f"{datetime.now(UTC):%Y-%m-%d}", 0)

    def add(self) -> None:
        counts = self._read()
        day = f"{datetime.now(UTC):%Y-%m-%d}"
        if counts.get(day, 0) >= self._per_day:
            raise OwnLimitReached(f"The limit of {self._per_day} calls a day is used up")
        counts[day] = counts.get(day, 0) + 1
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(counts))


class Throttle:
    """Waits when the last minute already holds the allowed number of calls."""

    def __init__(self, per_minute: int) -> None:
        self._per_minute = per_minute
        self._times: deque[float] = deque()
        self._lock = asyncio.Lock()

    async def wait(self) -> float:
        """Returns the milliseconds it waited."""
        start = time.monotonic()
        async with self._lock:
            now = time.monotonic()
            while self._times and now - self._times[0] >= 60:
                self._times.popleft()
            if len(self._times) >= self._per_minute:
                await asyncio.sleep(60 - (now - self._times[0]))
                self._times.popleft()
            self._times.append(time.monotonic())
        return round((time.monotonic() - start) * 1000, 1)


async def read_stream(request: dict[str, Any], on_text: OnText) -> Reply:
    text, usage = "", None
    try:
        # The library's timeout starts again with every piece, this one is for the whole answer
        async with asyncio.timeout(request["timeout"]):
            pieces = await litellm.acompletion(
                **request, stream=True, stream_options={"include_usage": True}
            )
            async for piece in pieces:
                usage = getattr(piece, "usage", None) or usage
                if piece.choices and (new := piece.choices[0].delta.content):
                    text += new
                    await on_text(text)
    except TimeoutError as error:
        raise litellm.exceptions.Timeout(
            "The answer took too long", model=request["model"], llm_provider=""
        ) from error
    return Reply(text, usage.prompt_tokens if usage else 0, usage.completion_tokens if usage else 0)


class LiteLLMClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._cache = Path(settings.cache_dir) / "llm"
        self._backup_first_until = 0.0
        self._throttle = Throttle(settings.llm_requests_per_minute)
        self._counter = CallCounter(
            Path(settings.cache_dir) / "llm_calls.json", settings.llm_requests_per_day
        )

    async def complete[T: BaseModel](
        self,
        step: str,
        prompt: str,
        output: type[T],
        log: list[LLMCall],
        check: Callable[[T], None] | None = None,
        on_text: OnText | None = None,
    ) -> T:
        """`check` may raise ValueError for rules that the type alone cannot express.

        With `on_text` the answer is streamed. The returned value is the same.
        """
        problem = ""
        for _ in range(2):  # invalid output gets one more chance, then fails clearly
            text = await self._send(step, prompt + problem, output, log, on_text)
            try:
                value = output.model_validate_json(text)
                if check:
                    check(value)
                return value
            except ValueError as error:  # ValidationError is a ValueError too
                reason = str(error.errors()) if isinstance(error, ValidationError) else str(error)
                problem = (
                    f"\n\nYour last output was rejected: {reason[:600]}\nSend a corrected one."
                )
        raise LLMError(f"{step}: the model sent invalid output twice")

    async def _send(
        self,
        step: str,
        prompt: str,
        output: type[BaseModel],
        log: list[LLMCall],
        on_text: OnText | None,
    ) -> str:
        s = self._settings
        saved = self._saved(s.llm_model, prompt, output)
        if s.llm_cache and saved.exists():
            content = json.loads(saved.read_text(encoding="utf-8"))
            log.append(LLMCall(**content["call"] | {"step": step, "cached": True}))
            if on_text:
                await on_text(content["text"])
            return str(content["text"])

        tries: list[Try] = []
        reply, waited_ms = await self._ask_models(prompt, output, tries, on_text)
        failed = [t.problem for t in tries if t.problem]
        call = LLMCall(
            step=step,
            model=tries[-1].model,
            input_tokens=reply.input_tokens,
            output_tokens=reply.output_tokens,
            latency_ms=tries[-1].latency_ms,
            waited_ms=waited_ms,
            retries=len(failed),
            retry_reasons=failed,
            tries=tries,
            cached=False,
        )
        log.append(call)
        if s.llm_cache:
            self._cache.mkdir(parents=True, exist_ok=True)
            # Saved under the model that really answered
            saved = self._saved(call.model, prompt, output)
            saved.write_text(json.dumps({"text": reply.text, "call": call.model_dump()}))
        return reply.text

    def _saved(self, model: str, prompt: str, output: type[BaseModel]) -> Path:
        schema = json.dumps(output.model_json_schema(), sort_keys=True)
        key = hashlib.sha256(f"{model}\n{schema}\n{prompt}".encode()).hexdigest()
        return self._cache / f"{key}.json"

    async def _ask_models(
        self, prompt: str, output: type[BaseModel], tries: list[Try], on_text: OnText | None
    ) -> tuple[Reply, float]:
        """The main model first, then the backup. Every try is written down in `tries`."""
        s = self._settings
        models = [s.llm_model] + ([s.llm_fallback_model] if s.llm_fallback_model else [])
        if time.monotonic() < self._backup_first_until:
            models.reverse()
        waited_ms = 0.0
        for model in models:
            is_last = model == models[-1]
            try:
                reply, waited = await self._ask_model(
                    model, prompt, output, tries, on_text, is_last
                )
                return reply, waited_ms + waited
            except OwnLimitReached:  # it protects the budget, so no backup may go around it
                raise
            except ProviderUnavailable as problem:
                if is_last:
                    raise
                if model == s.llm_model:
                    self._backup_first_until = time.monotonic() + s.llm_fallback_seconds
                logger.warning("%s: %s. Asking %s", model, problem, models[-1])
        raise AssertionError("unreachable")

    async def _ask_model(
        self,
        model: str,
        prompt: str,
        output: type[BaseModel],
        tries: list[Try],
        on_text: OnText | None,
        is_last: bool,
    ) -> tuple[Reply, float]:
        s = self._settings
        api_key = s.api_key(model)
        if not api_key:
            raise ProviderUnavailable(f"No API key in .env for {model}")
        waited_ms = 0.0
        for attempt in range(s.llm_retries + 1):
            waited_ms += await self._throttle.wait()
            self._counter.add()
            start = time.perf_counter()
            problem = ""
            try:
                request = {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": output,
                    "timeout": s.llm_timeout_seconds,
                    "num_retries": 0,  # we count and log every try ourselves
                    "api_key": api_key,
                }
                if on_text:
                    return await read_stream(request, on_text), waited_ms
                response = await litellm.acompletion(**request)
                usage = response.usage
                text = response.choices[0].message.content or ""
                return Reply(text, usage.prompt_tokens, usage.completion_tokens), waited_ms
            except openai.APIError as error:
                problem = type(error).__name__
                if not isinstance(error, TEMPORARY):  # wrong key, wrong model name, ...
                    raise ProviderUnavailable(f"Request refused: {problem}") from error
                if "PerDay" in str(error):
                    raise DailyLimitReached("The provider's daily limit is used up") from error
                # A slow model has cost enough time already, if somebody else can answer
                slow = isinstance(error, litellm.exceptions.Timeout) and not is_last
                if slow or attempt == s.llm_retries:
                    raise ProviderUnavailable(f"{problem} after {attempt + 1} tries") from error
            finally:
                latency_ms = round((time.perf_counter() - start) * 1000, 1)
                tries.append(Try(model=model, problem=problem, latency_ms=latency_ms))
            await asyncio.sleep(2.0**attempt)
        raise AssertionError("unreachable")
