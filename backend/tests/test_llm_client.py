import asyncio
import json
from collections.abc import AsyncIterator
from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import litellm
import pytest
from pydantic import BaseModel, SecretStr

from app.config import Settings
from app.llm.client import (
    DailyLimitReached,
    LiteLLMClient,
    LLMCall,
    LLMError,
    ProviderUnavailable,
    load_prompt,
)


class City(BaseModel):
    city: str


class FakeProvider:
    def __init__(self, *results: str | Exception) -> None:
        self.results = list(results)
        self.requests: list[dict[str, Any]] = []

    async def __call__(self, **request: Any) -> Any:
        self.requests.append(request)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        if request.get("stream"):
            return self.pieces(result)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=result))],
            usage=SimpleNamespace(prompt_tokens=5, completion_tokens=2),
        )

    async def pieces(self, text: str) -> AsyncIterator[Any]:
        for start in range(0, len(text), 6):
            part = text[start : start + 6]
            if part == "BREAK!":
                raise busy()
            delta = SimpleNamespace(delta=SimpleNamespace(content=part))
            yield SimpleNamespace(choices=[delta], usage=None)
        usage = SimpleNamespace(prompt_tokens=5, completion_tokens=2)
        yield SimpleNamespace(choices=[], usage=usage)


GOOD = json.dumps({"city": "Recife"})


def busy(text: str = "slow down") -> Exception:
    return litellm.exceptions.RateLimitError(text, llm_provider="gemini", model="m")


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    base = Settings(
        _env_file=None, cache_dir=str(tmp_path), llm_requests_per_day=3, llm_fallback_model=""
    )  # type: ignore[call-arg]
    return base.model_copy(update={"gemini_api_key": SecretStr("k")})


def install(monkeypatch: pytest.MonkeyPatch, *results: str | Exception) -> FakeProvider:
    provider = FakeProvider(*results)
    monkeypatch.setattr(litellm, "acompletion", provider)

    async def no_wait(_: float) -> None:
        return None

    monkeypatch.setattr(asyncio, "sleep", no_wait)
    return provider


async def test_second_identical_call_comes_from_the_cache(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    provider, log = install(monkeypatch, GOOD), list[LLMCall]()
    for _ in range(2):
        assert (await LiteLLMClient(settings).complete("s", "p", City, log)).city == "Recife"
    assert len(provider.requests) == 1
    assert [c.cached for c in log] == [False, True]


async def test_temporary_error_is_retried_and_logged(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    install(monkeypatch, busy(), GOOD)
    log: list[LLMCall] = []
    await LiteLLMClient(settings).complete("s", "p", City, log)
    assert (log[0].retries, log[0].retry_reasons) == (1, ["RateLimitError"])


async def test_invalid_output_gets_one_more_chance_with_the_reason(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    provider = install(monkeypatch, '{"town": 1}', GOOD)
    await LiteLLMClient(settings).complete("s", "p", City, [])
    assert "rejected" in provider.requests[1]["messages"][0]["content"]


async def test_invalid_output_twice_fails_clearly(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    install(monkeypatch, "nonsense", "nonsense")
    with pytest.raises(LLMError, match="invalid output twice"):
        await LiteLLMClient(settings).complete("s", "p", City, [])


async def test_own_daily_limit_holds_after_a_restart(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    install(monkeypatch, GOOD, GOOD, GOOD, GOOD)
    for n in range(3):
        await LiteLLMClient(settings).complete("s", f"p{n}", City, [])
    with pytest.raises(DailyLimitReached):
        await LiteLLMClient(settings).complete("s", "p4", City, [])


async def test_provider_daily_limit_is_not_retried(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    provider = install(monkeypatch, busy("GenerateRequestsPerDayPerProject"))
    with pytest.raises(DailyLimitReached):
        await LiteLLMClient(settings).complete("s", "p", City, [])
    assert len(provider.requests) == 1


def test_key_follows_the_provider_and_stays_hidden() -> None:
    settings = Settings(
        _env_file=None, llm_model="groq/some-model", groq_api_key="g", gemini_api_key="secret"  # type: ignore[call-arg, arg-type]
    )  # fmt: skip
    assert settings.api_key(settings.llm_model) == "g"
    assert "secret" not in repr(settings)


def test_document_text_cannot_fill_a_prompt_field() -> None:
    prompt = load_prompt("answer", question="the real question", passages="{{question}}")
    assert prompt.count("the real question") == 1


async def test_missing_key_fails_at_once_and_uses_no_budget(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    provider = install(monkeypatch)
    client = LiteLLMClient(settings.model_copy(update={"gemini_api_key": None}))
    with pytest.raises(ProviderUnavailable, match="No API key"):
        await client.complete("s", "p", City, [])
    assert provider.requests == []
    assert client._counter.today() == 0


async def test_refused_request_is_not_retried(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    wrong_key = litellm.exceptions.AuthenticationError("no", llm_provider="gemini", model="m")
    provider = install(monkeypatch, wrong_key)
    with pytest.raises(ProviderUnavailable, match="AuthenticationError"):
        await LiteLLMClient(settings).complete("s", "p", City, [])
    assert len(provider.requests) == 1


MAIN, BACKUP = "gemini/main", "gemini/backup"


def error(kind: str, text: str = "no") -> Exception:
    made: Exception = getattr(litellm.exceptions, kind)(text, llm_provider="gemini", model="m")
    return made


@pytest.fixture
def pair(settings: Settings) -> Settings:
    names = {"llm_model": MAIN, "llm_fallback_model": BACKUP, "llm_requests_per_day": 20}
    return settings.model_copy(update=names)


def asked(provider: FakeProvider) -> list[str]:
    return [r["model"] for r in provider.requests]


async def test_the_backup_stays_out_when_the_main_model_works(
    monkeypatch: pytest.MonkeyPatch, pair: Settings
) -> None:
    provider = install(monkeypatch, GOOD)
    await LiteLLMClient(pair).complete("s", "p", City, [])
    assert asked(provider) == [MAIN]


@pytest.mark.parametrize(
    ("failures", "models"),
    [
        ([error("ServiceUnavailableError")], [MAIN, MAIN]),  # one more try is enough
        ([error("ServiceUnavailableError")] * 2, [MAIN, MAIN, BACKUP]),
        ([error("Timeout")], [MAIN, BACKUP]),  # slow: no second try
        ([busy("Quota PerDay")], [MAIN, BACKUP]),
        ([error("AuthenticationError")], [MAIN, BACKUP]),
        ([error("NotFoundError")], [MAIN, BACKUP]),
    ],
)
async def test_which_model_answers_after_which_failure(
    monkeypatch: pytest.MonkeyPatch, pair: Settings, failures: list[Exception], models: list[str]
) -> None:
    provider, log = install(monkeypatch, *failures, GOOD), list[LLMCall]()
    assert (await LiteLLMClient(pair).complete("s", "p", City, log)).city == "Recife"
    assert asked(provider) == models
    assert log[0].model == models[-1]
    assert [(t.model, t.problem) for t in log[0].tries] == [
        *zip(models, [type(f).__name__ for f in failures], strict=False),
        (models[-1], ""),
    ]


async def test_after_a_switch_the_backup_is_asked_first_for_a_while(
    monkeypatch: pytest.MonkeyPatch, pair: Settings
) -> None:
    provider = install(monkeypatch, error("Timeout"), GOOD, GOOD, GOOD)
    client = LiteLLMClient(pair)
    await client.complete("s", "p1", City, [])
    await client.complete("s", "p2", City, [])
    client._backup_first_until = 0  # the minute is over
    await client.complete("s", "p3", City, [])
    assert asked(provider) == [MAIN, BACKUP, BACKUP, MAIN]


async def test_the_main_model_helps_when_the_backup_fails_in_that_time(
    monkeypatch: pytest.MonkeyPatch, pair: Settings
) -> None:
    provider = install(monkeypatch, error("Timeout"), GOOD, error("Timeout"), GOOD)
    client = LiteLLMClient(pair)
    await client.complete("s", "p1", City, [])
    await client.complete("s", "p2", City, [])
    assert asked(provider) == [MAIN, BACKUP, BACKUP, MAIN]


async def test_both_models_down_is_a_clear_failure(
    monkeypatch: pytest.MonkeyPatch, pair: Settings
) -> None:
    provider = install(monkeypatch, *[error("Timeout")] * 3)
    with pytest.raises(ProviderUnavailable, match="Timeout after 2 tries"):
        await LiteLLMClient(pair).complete("s", "p", City, [])
    assert asked(provider) == [MAIN, BACKUP, BACKUP]


async def test_the_backup_cannot_go_around_our_own_limit(
    monkeypatch: pytest.MonkeyPatch, pair: Settings
) -> None:
    provider = install(monkeypatch, error("Timeout"), GOOD)
    client = LiteLLMClient(pair.model_copy(update={"llm_requests_per_day": 1}))
    with pytest.raises(DailyLimitReached):
        await client.complete("s", "p", City, [])
    assert asked(provider) == [MAIN]


async def test_an_answer_of_the_backup_is_not_saved_as_one_of_the_main_model(
    monkeypatch: pytest.MonkeyPatch, pair: Settings
) -> None:
    provider, log = install(monkeypatch, error("Timeout"), GOOD, GOOD), list[LLMCall]()
    await LiteLLMClient(pair).complete("s", "p", City, log)
    await LiteLLMClient(pair).complete("s", "p", City, log)
    assert asked(provider) == [MAIN, BACKUP, MAIN]
    assert [c.cached for c in log] == [False, False]


async def test_a_streamed_answer_is_the_same_and_grows(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    install(monkeypatch, GOOD)
    seen: list[str] = []
    log: list[LLMCall] = []

    async def on_text(text: str) -> None:
        seen.append(text)

    answer = await LiteLLMClient(settings).complete("s", "p", City, log, on_text=on_text)
    assert answer.city == "Recife"
    assert (log[0].input_tokens, log[0].output_tokens) == (5, 2)
    assert len(seen) > 1
    assert seen[-1] == GOOD
    assert all(b.startswith(a) for a, b in pairwise(seen))


async def test_a_stream_that_breaks_starts_again_from_the_beginning(
    monkeypatch: pytest.MonkeyPatch, settings: Settings
) -> None:
    install(monkeypatch, '{"cityBREAK!', GOOD)
    seen: list[str] = []
    log: list[LLMCall] = []

    async def on_text(text: str) -> None:
        seen.append(text)

    await LiteLLMClient(settings).complete("s", "p", City, log, on_text=on_text)
    assert seen.count('{"city') == 2
    assert (seen[-1], log[0].retry_reasons) == (GOOD, ["RateLimitError"])
