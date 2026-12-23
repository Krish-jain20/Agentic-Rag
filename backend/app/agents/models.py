"""What the agents pass to each other."""

from typing import Any, Literal

from pydantic import BaseModel

from app.llm.client import LLMCall
from app.orders.database import Value
from app.retrieval.store import Passage

Outcome = Literal["answered", "not_enough_evidence"]


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    text: str


class Citation(BaseModel):
    chunk_id: str
    file: str
    page: int


class Claim(BaseModel):
    text: str
    citations: list[Citation]  # empty when the claim comes from the order database
    supported: bool | None = None  # what the claim check found. None: not checked
    warning: str = ""


class CodeInput(BaseModel):
    name: str
    value: float
    file: str
    page: int


class CodeResult(BaseModel):
    code: str
    output: str
    attempts: int
    inputs: list[CodeInput]


class QueryRun(BaseModel):
    """A query on the order database and what it returned."""

    sql: str
    columns: list[str]
    rows: list[list[Value]]
    cut: bool
    attempts: int

    @property
    def output(self) -> str:
        return "\n".join(" ".join(str(v) for v in row) for row in self.rows)


class Answer(BaseModel):
    outcome: Outcome
    claims: list[Claim] = []
    reason: str = ""  # why there is not enough evidence
    calculation: CodeResult | None = None
    queries: list[QueryRun] = []

    @property
    def text(self) -> str:
        return " ".join(c.text for c in self.claims) or self.reason


class Step(BaseModel):
    """One thing the system really did, with its time. The website replays these."""

    name: str
    started_ms: float
    duration_ms: float
    detail: dict[str, Any]


class Run(BaseModel):
    """Everything about one question. Saved for the evals and the website."""

    question: str
    full_question: str = ""  # after rewriting
    route: str = ""
    steps: list[Step] = []
    calls: list[LLMCall] = []
    passages: list[Passage] = []
    answer: Answer | None = None
