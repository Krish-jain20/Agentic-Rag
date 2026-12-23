import asyncio
import json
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
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=result))],
            usage=SimpleNamespace(prompt_tokens=5, completion_tokens=2),
        )


GOOD = json.dumps({"city": "Recife"})


def busy(text: str = "slow down") -> Exception:
    return litellm.exceptions.RateLimitError(text, llm_provider="gemini", model="m")


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    base = Settings(_env_file=None, cache_dir=str(tmp_path), llm_requests_per_day=3)  # type: ignore[call-arg]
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
    assert settings.api_key() == "g"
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
