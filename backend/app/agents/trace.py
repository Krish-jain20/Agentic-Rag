"""Where did the time and the tokens of one run go?"""

from pydantic import BaseModel

from app.agents.models import Run


class TraceStep(BaseModel):
    name: str
    started_ms: float
    duration_ms: float
    model_ms: float = 0  # time in which the model was working
    retry_ms: float = 0  # failed tries and the pause after them
    calls: int = 0
    cached_calls: int = 0  # answers from the development cache took no real time
    input_tokens: int = 0
    output_tokens: int = 0
    retries: int = 0


def trace(run: Run) -> list[TraceStep]:
    """Calls are saved in the order of the steps, so each step takes the next ones with its name.

    The wait in our own free-tier queue is taken out: it says nothing about the system.
    """
    steps = []
    queued = 0.0
    calls = list(run.calls)
    for step in run.steps:
        own = []
        while calls and calls[0].step == step.name:
            own.append(calls.pop(0))
        waited = sum(c.waited_ms for c in own)
        duration = max(0.0, step.duration_ms - waited)
        model = sum(c.latency_ms for c in own if not c.cached)
        retries = sum(c.retries for c in own if not c.cached)
        steps.append(
            TraceStep(
                name=step.name,
                started_ms=round(step.started_ms - queued, 1),
                duration_ms=round(duration, 1),
                model_ms=round(model, 1),
                retry_ms=round(max(0.0, duration - model), 1) if retries else 0,
                calls=len(own),
                cached_calls=sum(c.cached for c in own),
                input_tokens=sum(c.input_tokens for c in own),
                output_tokens=sum(c.output_tokens for c in own),
                retries=retries,
            )
        )
        queued += waited
    return steps


def total_ms(steps: list[TraceStep]) -> float:
    return round(max((s.started_ms + s.duration_ms for s in steps), default=0.0), 1)
