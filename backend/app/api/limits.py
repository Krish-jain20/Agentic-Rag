"""Protects the free model quota: each visitor gets a few questions per minute and per day."""

import time
from collections import defaultdict, deque


class VisitorLimit:
    """Kept in memory, so it works for one backend process. A restart clears it."""

    def __init__(self, per_minute: int, per_day: int) -> None:
        self._rules = ((60, per_minute), (86_400, per_day))
        self._times: defaultdict[str, deque[float]] = defaultdict(deque)

    def allow(self, visitor: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        times = self._times[visitor]
        while times and now - times[0] >= 86_400:
            times.popleft()
        if any(sum(now - t < seconds for t in times) >= most for seconds, most in self._rules):
            return False
        times.append(now)
        return True
