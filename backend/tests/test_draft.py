import json
from typing import Any

import pytest

from app.agents.evidence import draft_claims
from app.agents.recorder import Recorder

ANSWER = json.dumps(
    {
        "enough_evidence": True,
        "claims": [{"text": "First.", "passages": [1]}, {"text": "Second.", "passages": [2]}],
        "missing": "",
    }
)


def test_claims_appear_word_by_word() -> None:
    seen = [draft_claims(ANSWER[:n]) for n in range(len(ANSWER) + 1)]
    assert seen[0] == []
    assert ["Fir"] in seen
    assert ["First.", "Sec"] in seen
    assert seen[-1] == ["First.", "Second."]


@pytest.mark.parametrize(
    "text", ["", "nonsense", "[1", '{"claims": 3}', '{"claims": [3, {"text": null}]}']
)
def test_a_strange_draft_shows_nothing(text: str) -> None:
    assert draft_claims(text) == []


def test_no_draft_of_a_refusal() -> None:
    text = '{"enough_evidence": false, "claims": [{"text": "Maybe"'
    assert draft_claims(text) == []


async def test_only_new_words_are_passed_on() -> None:
    got: list[dict[str, Any]] = []

    async def listen(kind: str, name: str, detail: dict[str, Any]) -> None:
        got.append({"kind": kind, **detail})

    recorder = Recorder("q", listen)
    async with recorder.step("write_answer") as detail:
        on_text = recorder.show_draft("write_answer", detail)
        for n in range(len(ANSWER) + 1):
            await on_text(ANSWER[:n])
        assert "first_words_ms" in detail
    drafts = [g["claims"] for g in got if g["kind"] == "draft"]
    assert len(drafts) == len("First.") + len("Second.")
    assert drafts[-1] == ["First.", "Second."]
