"""Stand-ins for the model and the search. Unit tests need no key and no network."""

from collections.abc import Callable, Sequence
from typing import Any

from pydantic import BaseModel

from app.llm.client import LLMCall
from app.orders.database import QueryResult
from app.retrieval.store import Passage
from app.sandbox.client import SandboxResult


def passage(n: int, text: str = "some text", file: str = "a.pdf") -> Passage:
    return Passage(chunk_id=f"{file}#p{n}#0", file=file, page=n, text=text, score=1 / n)


class FakeLLM:
    """Returns prepared outputs in order and keeps the prompts it received."""

    def __init__(self, *outputs: dict[str, Any]) -> None:
        self.outputs = list(outputs)
        self.prompts: list[tuple[str, str]] = []

    async def complete[T: BaseModel](
        self,
        step: str,
        prompt: str,
        output: type[T],
        log: list[LLMCall],
        check: Callable[[T], None] | None = None,
    ) -> T:
        self.prompts.append((step, prompt))
        log.append(
            LLMCall(
                step=step, model="fake", input_tokens=1, output_tokens=1,
                latency_ms=0, retries=0, cached=False,
            )
        )  # fmt: skip
        value = output.model_validate(self.outputs.pop(0))
        if check:
            check(value)
        return value


class FakeRetriever:
    def __init__(self, passages: list[Passage]) -> None:
        self.passages = passages
        self.queries: list[str] = []

    async def search(self, query: str, k: int) -> list[Passage]:
        self.queries.append(query)
        return self.passages[:k]


class FakeSandbox:
    def __init__(self, *results: SandboxResult) -> None:
        self.results = list(results)
        self.programs: list[str] = []

    async def run(self, code: str) -> SandboxResult:
        self.programs.append(code)
        return self.results.pop(0)


class FakeEntailment:
    def __init__(self, sure: float = 1.0) -> None:
        self.sure = sure

    async def entails(self, pairs: Sequence[tuple[str, str]]) -> list[float]:
        return [self.sure] * len(pairs)


class FakeOrders:
    def __init__(self, *results: QueryResult | Exception) -> None:
        self.results = list(results)
        self.queries: list[str] = []

    async def run(self, query: str) -> QueryResult:
        self.queries.append(query)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result
