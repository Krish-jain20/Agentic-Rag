"""The only place that talks to a language model.

`complete` sends a prompt and returns a checked Pydantic object. It handles the cache, the free-tier
limits, the timeout, a simple retry and the log. Change LLM_MODEL to use another provider.
"""

import asyncio
import hashlib
import json
import time
from collections import deque
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

import litellm
import openai  # LiteLLM's errors are subclasses of these
from pydantic import BaseModel, ValidationError

from app.config import Settings

litellm.suppress_debug_info = True  # its hints hide our own error message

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


class LLMCall(BaseModel):
    step: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    waited_ms: float = 0  # time in our own free-tier queue, not part of the system's speed
    retries: int
    retry_reasons: list[str] = []
    cached: bool


class LLM(Protocol):
    async def complete[T: BaseModel](
        self,
        step: str,
        prompt: str,
        output: type[T],
        log: list[LLMCall],
        check: Callable[[T], None] | None = None,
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
            raise DailyLimitReached(f"The limit of {self._per_day} calls a day is used up")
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


class LiteLLMClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._cache = Path(settings.cache_dir) / "llm"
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
    ) -> T:
        """`check` may raise ValueError for rules that the type alone cannot express."""
        problem = ""
        for _ in range(2):  # invalid output gets one more chance, then fails clearly
            text = await self._send(step, prompt + problem, output, log)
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
        self, step: str, prompt: str, output: type[BaseModel], log: list[LLMCall]
    ) -> str:
        s = self._settings
        schema = json.dumps(output.model_json_schema(), sort_keys=True)
        key = hashlib.sha256(f"{s.llm_model}\n{schema}\n{prompt}".encode()).hexdigest()
        cached = self._cache / f"{key}.json"
        if s.llm_cache and cached.exists():
            saved = json.loads(cached.read_text(encoding="utf-8"))
            log.append(LLMCall(**saved["call"] | {"step": step, "cached": True}))
            return str(saved["text"])

        response, reasons, latency_ms, waited_ms = await self._with_retry(prompt, output)
        text = response.choices[0].message.content or ""
        call = LLMCall(
            step=step,
            model=s.llm_model,
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens,
            latency_ms=latency_ms,
            waited_ms=waited_ms,
            retries=len(reasons),
            retry_reasons=reasons,
            cached=False,
        )
        log.append(call)
        if s.llm_cache:
            self._cache.mkdir(parents=True, exist_ok=True)
            cached.write_text(json.dumps({"text": text, "call": call.model_dump()}))
        return text

    async def _with_retry(
        self, prompt: str, output: type[BaseModel]
    ) -> tuple[Any, list[str], float, float]:
        s = self._settings
        api_key = s.api_key()
        if not api_key:
            raise ProviderUnavailable(f"No API key in .env for {s.llm_model}")
        reasons: list[str] = []
        waited_ms = 0.0
        for attempt in range(s.llm_retries + 1):
            waited_ms += await self._throttle.wait()
            self._counter.add()
            start = time.perf_counter()
            try:
                response = await litellm.acompletion(
                    model=s.llm_model,
                    messages=[{"role": "user", "content": prompt}],
                    response_format=output,
                    timeout=s.llm_timeout_seconds,
                    num_retries=0,  # we count and log every try ourselves
                    api_key=api_key,
                )
                latency_ms = round((time.perf_counter() - start) * 1000, 1)
                return response, reasons, latency_ms, waited_ms
            except TEMPORARY as error:
                if "PerDay" in str(error):
                    raise DailyLimitReached("The provider's daily limit is used up") from error
                reasons.append(type(error).__name__)
                if attempt == s.llm_retries:
                    raise ProviderUnavailable(f"{reasons[-1]} after {attempt + 1} tries") from error
                await asyncio.sleep(2.0**attempt)
            except openai.APIError as error:  # wrong key, wrong model name, ...
                raise ProviderUnavailable(f"Request refused: {type(error).__name__}") from error
        raise AssertionError("unreachable")
