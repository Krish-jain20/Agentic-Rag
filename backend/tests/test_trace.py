from app.agents.models import Run, Step
from app.agents.trace import total_ms, trace
from app.llm.client import LLMCall
from evals.runners.trace import report


def step(name: str, started: float, duration: float) -> Step:
    return Step(name=name, started_ms=started, duration_ms=duration, detail={})


def call(name: str, latency: float, waited: float = 0, retries: int = 0) -> LLMCall:
    return LLMCall(
        step=name, model="m", input_tokens=100, output_tokens=10, latency_ms=latency,
        waited_ms=waited, retries=retries, cached=False,
    )  # fmt: skip


RUN = Run(
    question="q",
    steps=[
        step("plan", 0, 1500),
        step("search", 1500, 100),
        step("write_answer", 1600, 3000),
        step("search", 4600, 100),
        step("write_answer", 4700, 900),
    ],
    calls=[
        call("plan", 500, waited=1000),
        call("write_answer", 600, retries=1),
        call("write_answer", 400),
        call("write_answer", 899),
    ],
)


def test_queue_time_is_taken_out_and_later_steps_move_forward() -> None:
    steps = trace(RUN)
    assert [(s.started_ms, s.duration_ms) for s in steps[:3]] == [(0, 500), (500, 100), (600, 3000)]
    assert total_ms(steps) == 4600


def test_failed_tries_are_shown_as_their_own_time() -> None:
    first = trace(Run(question="q", steps=RUN.steps[2:3], calls=RUN.calls[1:2]))[0]
    assert (first.model_ms, first.retry_ms, first.retries) == (600, 2400, 1)


def test_two_calls_in_one_step_are_added() -> None:
    run = Run(question="q", steps=RUN.steps[2:3], calls=RUN.calls[1:3])
    assert (trace(run)[0].calls, trace(run)[0].input_tokens) == (2, 200)


def test_an_answer_from_the_cache_takes_no_model_time() -> None:
    cached = call("plan", 500).model_copy(update={"cached": True})
    run = Run(question="q", steps=[step("plan", 0, 2)], calls=[cached])
    assert (trace(run)[0].model_ms, trace(run)[0].cached_calls) == (0, 1)


def saved(run: Run, **changes: object) -> dict[str, object]:
    return {
        "id": "a", "latency_ms": 1600.0, "llm_calls": 1, "tokens": 110, "run": run.model_dump()
    } | changes  # fmt: skip


def test_report_adds_up_and_names_every_gap() -> None:
    run = Run(
        question="q",
        steps=[step("plan", 0, 1500), step("search", 1500, 100)],
        calls=[call("plan", 1499)],
    )
    metrics, rows = report([saved(run)])
    assert metrics["steps_explain_at_least"] == 1.0
    assert metrics["does_not_add_up"] == []
    assert metrics["by_step"]["plan"]["duration_ms_p50"] == 1500
    assert metrics["by_step"]["plan"]["share_of_time"] == 0.938
    assert rows[0]["steps"][1]["name"] == "search"
    assert report([saved(run, tokens=111)])[0]["does_not_add_up"] == ["a"]


def test_no_times_when_answers_came_from_the_cache() -> None:
    cached = call("plan", 500).model_copy(update={"cached": True})
    run = Run(question="q", steps=[step("plan", 0, 2)], calls=[cached])
    metrics, _ = report([saved(run, latency_ms=2.0)])
    assert metrics["latency_ms_p50"] is None
    assert metrics["by_step"]["plan"]["duration_ms_p50"] is None
