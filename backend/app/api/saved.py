"""Answers that were given before. Only the exact same question gets one, never a similar one."""

import json
import time
from collections import OrderedDict
from datetime import UTC, datetime
from typing import Any

from app.agents.models import Run, Turn


class SavedAnswers:
    def __init__(self, limit: int, seconds: float) -> None:
        self._limit = limit
        self._seconds = seconds
        self._runs: OrderedDict[str, tuple[float, str, Run]] = OrderedDict()

    @staticmethod
    def key(question: str, history: list[Turn], index: str) -> str:
        """`index` stands for the content of the search index. New documents, new answers."""
        words: Any = [" ".join(question.split()), [t.model_dump() for t in history], index]
        return json.dumps(words)

    def get(self, key: str) -> tuple[str, Run] | None:
        saved = self._runs.get(key)
        if saved is None:
            return None
        until, created, run = saved
        if time.monotonic() >= until:
            del self._runs[key]
            return None
        self._runs.move_to_end(key)
        return created, run

    def add(self, key: str, run: Run) -> None:
        created = datetime.now(UTC).isoformat(timespec="seconds")
        self._runs[key] = (time.monotonic() + self._seconds, created, run)
        while len(self._runs) > self._limit:
            self._runs.popitem(last=False)
