"""Checks every claim against the passages it names. No language model writes anything here.

1. Code: every number of the claim must stand in a cited passage, the question or the output.
2. A small local NLI model: does the text of the passage say what the claim says?

A claim that repeats a number printed by the program needs no second check. The inputs of the
program were already compared with the passages, and a table cannot "say" a sum. The same is true
for a number that the order database returned.
"""

import asyncio
import re
from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel
from sentence_transformers import CrossEncoder

from app.agents.models import Answer
from app.retrieval.store import Passage

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
SENTENCE_END = re.compile(r"(?<=[^\d\s][.!?])\s+(?=[A-Z])")
WINDOW = 3  # up to this many sentences are read together, so "it" and "this" keep their meaning
READ = 6  # groups of sentences the model reads for each claim; all of them took seconds
FULL_LINE = 72  # a shorter line is a heading, a table row or the end of a paragraph


class Entailment(Protocol):
    """How sure the model is, from 0 to 1, that each premise proves its hypothesis."""

    async def entails(self, pairs: Sequence[tuple[str, str]]) -> list[float]: ...


class LocalEntailment:
    def __init__(self, model_name: str, revision: str) -> None:
        self._model = CrossEncoder(model_name, revision=revision, device="cpu")
        self._column = int(self._model.config.label2id["entailment"])

    def _predict(self, pairs: list[tuple[str, str]]) -> list[float]:
        rows = self._model.predict(pairs, apply_softmax=True, show_progress_bar=False)
        return [float(row[self._column]) for row in rows]

    async def entails(self, pairs: Sequence[tuple[str, str]]) -> list[float]:
        return await asyncio.to_thread(self._predict, list(pairs)) if pairs else []


class Verdict(BaseModel):
    supported: bool
    reason: str = ""
    entailment: float | None = None  # None when the model was not asked


def numbers(text: str) -> set[float]:
    return {float(n.replace(",", "")) for n in NUMBER.findall(text)}


def words(text: str) -> set[str]:
    return set(re.findall(r"[^\W_]+", text.lower()))


def windows(text: str) -> list[str]:
    """Every sentence alone and with its neighbours. Lines cut at the page width are joined."""
    units: list[str] = []
    held = ""
    for line in filter(None, map(str.strip, text.splitlines())):
        held = f"{held} {line}".strip()
        if len(line) >= FULL_LINE and line[-1] not in ".:!?":
            continue
        units += SENTENCE_END.split(held)
        held = ""
    if held:
        units.append(held)
    return [
        " ".join(units[i : i + size])
        for size in range(1, min(WINDOW, len(units)) + 1)
        for i in range(len(units) - size + 1)
    ]


def names_in_rows(answer: Answer) -> set[str]:
    """Texts that the order database returned, for example a state or a category."""
    values = [v for q in answer.queries for row in q.rows for v in row]
    return {
        w for v in values if isinstance(v, str) for w in words(v.replace("_", " ")) if len(w) > 1
    }


def squash(text: str) -> str:
    return " ".join(text.lower().split()).rstrip(".")


def closest(parts: list[str], claim: str) -> list[str]:
    """The parts that share the most words with the claim. Shorter parts win a tie."""
    wanted = words(claim)
    return sorted(parts, key=lambda p: (-len(words(p) & wanted), len(p)))[:READ]


def title(passage: Passage) -> str:
    """The writer of the answer sees the file name, so the checker must see it too."""
    return re.sub(r"[_-]", " ", passage.file.removesuffix(".pdf"))


async def verify(
    model: Entailment, limit: float, question: str, answer: Answer, passages: list[Passage]
) -> list[Verdict]:
    """One verdict for each claim, in the same order."""
    by_id = {p.chunk_id: p for p in passages}
    outputs = [q.output for q in answer.queries]
    if answer.calculation:
        outputs.append(answer.calculation.output)
    output = "\n".join(outputs)
    verdicts: list[Verdict | None] = []
    pairs: list[tuple[str, str]] = []
    owner: list[int] = []
    for index, claim in enumerate(answer.claims):
        cited = [by_id[c.chunk_id] for c in claim.citations]
        known = numbers(" ".join([question, output, *(f"{title(p)} {p.text}" for p in cited)]))
        unknown = sorted(numbers(claim.text) - known)
        if unknown:
            listed = ", ".join(f"{n:,g}" for n in unknown)
            verdicts.append(Verdict(supported=False, reason=f"{listed} is not in the source"))
        elif numbers(claim.text) & numbers(output) - numbers(question):
            verdicts.append(Verdict(supported=True))
        elif not claim.citations and names_in_rows(answer) & words(claim.text.replace("_", " ")):
            verdicts.append(Verdict(supported=True))  # like the numbers: the query returned it
        elif any(squash(claim.text) in squash(p.text) for p in cited):
            verdicts.append(Verdict(supported=True))  # word for word, so nothing is left to judge
        else:
            verdicts.append(None)
            parts = [f"{title(p)}. {part}" for p in cited for part in windows(p.text)]
            parts = closest(parts, claim.text)
            pairs += [(part, claim.text) for part in parts]
            owner += [index] * len(parts)
    scores = await model.entails(pairs)
    result = []
    for index, verdict in enumerate(verdicts):
        if verdict is None:
            best = max((s for s, o in zip(scores, owner, strict=True) if o == index), default=0.0)
            supported = best >= limit
            reason = "" if supported else "The source does not clearly say this"
            verdict = Verdict(supported=supported, reason=reason, entailment=round(best, 4))
        result.append(verdict)
    return result
