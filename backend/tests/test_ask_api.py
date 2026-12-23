import json
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.agents.models import Answer, Run, Step, Turn
from app.agents.recorder import Listener
from app.api.ask import IndexVersion
from app.api.limits import VisitorLimit
from app.api.saved import SavedAnswers
from app.config import Settings
from app.llm.client import DailyLimitReached, LLMError, ProviderUnavailable
from app.main import app
from app.sandbox.client import SandboxUnavailable


class FakeSystem:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.history: list[Turn] = []
        self.asked = 0

    async def ask(
        self, question: str, history: list[Turn], listener: Listener | None = None
    ) -> Run:
        self.history = history
        self.asked += 1
        assert listener
        await listener("start", "search", {})
        if self.error:
            raise self.error
        await listener("end", "search", {"passages": []})
        await listener("draft", "write_answer", {"claims": ["Not yet"]})
        step = Step(name="search", started_ms=0, duration_ms=1, detail={"passages": []})
        return Run(
            question=question,
            steps=[step],
            answer=Answer(outcome="not_enough_evidence", reason="No."),
        )


def index_named(*versions: str | None) -> IndexVersion:
    """Returns the versions in order, and the last one from then on."""
    left = list(versions)

    async def version() -> str | None:
        return left.pop(0) if len(left) > 1 else left[0]

    return version


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Without `with`, the real start-up (model, Qdrant) does not run
    app.state.settings = Settings()
    app.state.visitor_limit = VisitorLimit(per_minute=2, per_day=3)
    app.state.system = FakeSystem()
    app.state.saved_answers = SavedAnswers(limit=2, seconds=60)
    app.state.index_version = index_named("v1")
    yield TestClient(app)


def events(text: str) -> list[tuple[str, dict[str, Any]]]:
    parts = [block.split("\n") for block in text.strip().split("\n\n")]
    return [(p[0].removeprefix("event: "), json.loads(p[1].removeprefix("data: "))) for p in parts]


def test_streams_steps_and_then_the_run(client: TestClient) -> None:
    history = [{"role": "user", "text": "before"}]
    response = client.post("/ask", json={"question": " Why? ", "history": history})
    got = events(response.text)
    assert [name for name, _ in got] == ["step", "step", "draft", "run"]
    assert got[-1][1]["question"] == "Why?"
    assert app.state.system.history[0].text == "before"


def test_the_log_has_the_trace_but_not_the_question(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level("INFO", logger="app"):
        client.post("/ask", json={"question": "Is Maria ill?"})
    lines = [json.loads(r.message) for r in caplog.records if r.name.startswith("app")]
    assert lines[0]["outcome"] == "not_enough_evidence"
    assert "Maria" not in caplog.text


@pytest.mark.parametrize(
    ("error", "kind"),
    [
        (DailyLimitReached("x"), "limit_reached"),
        (ProviderUnavailable("x"), "unavailable"),
        (SandboxUnavailable("x"), "unavailable"),
        (LLMError("x"), "failed"),
        (RuntimeError("secret path /srv"), "failed"),
    ],
)
def test_problems_are_named_without_inner_details(
    client: TestClient, error: Exception, kind: str
) -> None:
    app.state.system = FakeSystem(error)
    name, data = events(client.post("/ask", json={"question": "q"}).text)[-1]
    assert (name, data["kind"]) == ("problem", kind)
    assert "secret" not in data["message"]


@pytest.mark.parametrize("body", [{"question": ""}, {"question": "x" * 501}, {}])
def test_bad_input_is_refused(client: TestClient, body: dict[str, Any]) -> None:
    assert client.post("/ask", json=body).status_code == 422


def test_visitor_limit(client: TestClient) -> None:
    codes = [client.post("/ask", json={"question": "q"}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_invented_visitor_header_does_not_avoid_the_limit(client: TestClient) -> None:
    codes = [
        client.post("/ask", json={"question": "q"}, headers={"x-visitor": str(n)}).status_code
        for n in range(3)
    ]
    assert codes[-1] == 429


def test_our_own_website_may_name_the_visitor(client: TestClient) -> None:
    app.state.settings = Settings(site_token=SecretStr("right"))

    def ask(token: str, visitor: str) -> int:
        headers = {"x-visitor": visitor, "x-site-token": token}
        return client.post("/ask", json={"question": "q"}, headers=headers).status_code

    assert [ask("right", str(n)) for n in range(4)] == [200] * 4
    assert [ask("wrong", str(n)) for n in range(3)] == [200, 200, 429]


def test_limits_per_minute_and_per_day() -> None:
    limit = VisitorLimit(per_minute=2, per_day=3)
    assert [limit.allow("a", now=t) for t in (0, 1, 2, 70, 140)] == [True, True, False, True, False]
    assert limit.allow("b", now=2)
    assert limit.allow("a", now=86_500)


def ask(client: TestClient, question: str, history: list[dict[str, str]] | None = None) -> Any:
    app.state.visitor_limit = VisitorLimit(per_minute=9, per_day=9)
    response = client.post("/ask", json={"question": question, "history": history or []})
    return events(response.text)


def test_the_same_question_is_answered_from_memory(client: TestClient) -> None:
    first, second = ask(client, "Revenue in April?"), ask(client, " Revenue  in April? ")
    assert app.state.system.asked == 1
    assert "saved_at" not in first[-1][1]
    assert second[-1][1].pop("saved_at")
    assert second[-1] == first[-1]
    assert [name for name, _ in second] == ["step", "step", "run"]  # the real steps, no draft


@pytest.mark.parametrize("other", ["Revenue in May?", "revenue in april?"])
def test_a_similar_question_is_never_answered_from_memory(client: TestClient, other: str) -> None:
    ask(client, "Revenue in April?")
    ask(client, other)
    assert app.state.system.asked == 2


def test_the_same_words_in_another_conversation_are_another_question(client: TestClient) -> None:
    ask(client, "And in May?", [{"role": "user", "text": "Revenue in April?"}])
    ask(client, "And in May?", [{"role": "user", "text": "Refunds in April?"}])
    assert app.state.system.asked == 2


@pytest.mark.parametrize(
    "versions",
    [["v1", "v1", "v2"], ["v1", "v2", "v2"], [None]],
    ids=["changed later", "changed while answering", "unfinished index"],
)
def test_no_old_answer_after_the_documents_changed(
    client: TestClient, versions: list[str | None]
) -> None:
    app.state.index_version = index_named(*versions)
    ask(client, "q")
    ask(client, "q")
    assert app.state.system.asked == 2


def test_a_failed_question_is_not_saved(client: TestClient) -> None:
    app.state.system = FakeSystem(LLMError("x"))
    ask(client, "q")
    ask(client, "q")
    assert app.state.system.asked == 2


def test_saved_answers_end_with_time_and_number() -> None:
    old = SavedAnswers(limit=2, seconds=0)
    old.add("a", Run(question="a"))
    assert old.get("a") is None
    saved = SavedAnswers(limit=2, seconds=60)
    for name in "abc":
        saved.add(name, Run(question=name))
    assert [saved.get(name) is not None for name in "abc"] == [False, True, True]
