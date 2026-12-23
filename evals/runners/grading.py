"""Grade one answer with code. No LLM judges another LLM here."""

import re
from typing import Any

from app.agents.models import Answer
from evals.runners.dataset import Case

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def numbers_in(text: str) -> list[float]:
    return [float(n.replace(",", "")) for n in NUMBER.findall(text)]


def grade(case: Case, answer: Answer) -> dict[str, Any]:
    """`correct` needs the right behaviour, every expected number and every expected phrase."""
    abstained = answer.outcome == "not_enough_evidence"
    if case.expected_behaviour == "abstain" or abstained:
        right = abstained == (case.expected_behaviour == "abstain")
        return {"behaviour_ok": right, "correct": right, "missing": []}

    found, text = numbers_in(answer.text), answer.text.lower()
    missing: list[str] = [
        str(n.value)
        for n in case.numbers
        if not any(abs(f - n.value) <= n.tolerance * abs(n.value) + 1e-9 for f in found)
    ]
    missing += [
        " or ".join(group)
        for group in case.must_include
        if not any(phrase in text for phrase in group)
    ]
    return {"behaviour_ok": True, "correct": not missing, "missing": missing}
