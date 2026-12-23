"""Load the labelled questions. The JSONL file is never changed by code."""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

DATASETS = Path(__file__).resolve().parents[1] / "datasets"
SMOKE_IDS = [
    "fact-01", "fact-06", "calc-01", "follow-01", "none-01",
    "none-05", "code-01", "similar-02", "multi-03", "version-02",
]  # fmt: skip


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    text: str


class Source(BaseModel, frozen=True):
    file: str
    page: int


class ExpectedNumber(BaseModel):
    value: float
    tolerance: float  # relative: 0.01 accepts 1% difference


class Case(BaseModel):
    id: str
    type: str
    question: str
    history: list[Turn]
    expected_answer: str
    expected_behaviour: Literal["answer", "abstain"]
    route: Literal["retrieval", "code", "both", "sql", "sql_and_documents", "out_of_scope"]
    sources: list[Source]
    facts: list[str]
    numbers: list[ExpectedNumber]
    # For answers in words. Every group needs at least one of its phrases in the answer
    must_include: list[list[str]]
    note: str | None


def load(name: str = "v1_40") -> list[Case]:
    lines = (DATASETS / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
    return [Case.model_validate(json.loads(line)) for line in lines]


def without_sql(cases: list[Case]) -> list[Case]:
    """The SQL agent arrives in U11. Until then its questions are left out of every score."""
    return [c for c in cases if c.type != "sql"]
