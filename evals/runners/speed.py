"""How long does a visitor wait? For the first words, for the finished answer, and the second time.

Run: make eval-speed VERSION=u9

It starts the real API without the response cache and asks it over HTTP, like the website does.
"""

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import httpx

from app.agents.models import Run
from app.config import get_settings
from evals.runners import results
from evals.runners.dataset import Case, load
from evals.runners.grading import grade
from evals.runners.metrics import percentile

API = "http://127.0.0.1:8001"
# One of each common kind. All were answered before, so there is an answer to stream
CASES = ["fact-02", "code-01", "calc-01", "similar-01", "version-01"]


async def ask(client: httpx.AsyncClient, case: Case) -> dict[str, Any]:
    start = time.perf_counter()
    first_words = run = None
    name = ""
    async with client.stream("POST", "/ask", json={"question": case.question}) as reply:
        reply.raise_for_status()
        async for line in reply.aiter_lines():
            now = round((time.perf_counter() - start) * 1000, 1)
            if line.startswith("event: "):
                name = line.removeprefix("event: ")
                if name == "draft" and first_words is None:
                    first_words = now
            elif name == "run" and line.startswith("data: "):
                run = json.loads(line.removeprefix("data: "))
            elif name == "problem" and line.startswith("data: "):
                raise SystemExit(f"{case.id}: {line}")
    if run is None:
        raise SystemExit(f"{case.id}: no answer arrived")
    waited = sum(c["waited_ms"] for c in run["calls"]) if "saved_at" not in run else 0
    if waited > 10:  # taking a free place takes a moment too
        raise SystemExit("A call waited in our own queue, so the times are not real")
    return {"first_words_ms": first_words, "finished_ms": now, "run": run}


async def measure(version: str) -> list[dict[str, Any]]:
    cases = {c.id: c for c in load()}
    # Finished questions are kept, because a stopped run would waste its model calls
    progress = Path(get_settings().cache_dir) / "eval" / f"{version}-speed.jsonl"
    rows = (
        [json.loads(line) for line in progress.read_text().splitlines()]
        if progress.exists()
        else []
    )
    async with httpx.AsyncClient(base_url=API, timeout=120) as client:
        for _ in range(120):
            try:
                if (await client.get("/health")).is_success:
                    break
            except httpx.TransportError:
                await asyncio.sleep(0.5)
        for name in CASES[len(rows) :]:
            case = cases[name]
            first, second = await ask(client, case), await ask(client, case)
            answer = Run.model_validate(first["run"]).answer
            rows.append(
                {
                    "id": name,
                    "question": case.question,
                    "correct_by_code": grade(case, answer)["correct"] if answer else False,
                    "first_words_ms": first["first_words_ms"],
                    "finished_ms": first["finished_ms"],
                    "repeated_ms": second["finished_ms"],
                    "repeated_was_saved": "saved_at" in second["run"],
                    "repeated_is_the_same": second["run"]["answer"] == first["run"]["answer"],
                    "llm_calls": len(first["run"]["calls"]),
                    "models": sorted({c["model"] for c in first["run"]["calls"]}),
                    "retries": sum(c["retries"] for c in first["run"]["calls"]),
                    "run": first["run"],
                }
            )
            with progress.open("a") as file:
                file.write(json.dumps(rows[-1]) + "\n")
            print({k: v for k, v in rows[-1].items() if k not in ("run", "question")})
            if name != CASES[-1]:
                await asyncio.sleep(20)  # stays under the calls allowed in a minute
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    env = os.environ | {"LLM_CACHE": "false", "VISITOR_PER_MINUTE": "100"}
    command = [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8001"]
    api = subprocess.Popen(command, env=env, stdout=subprocess.DEVNULL)  # noqa: S603, fixed command
    try:
        rows = asyncio.run(measure(args.version))
    finally:
        api.terminate()
    earlier = [1 - r["first_words_ms"] / r["finished_ms"] for r in rows if r["first_words_ms"]]
    metrics = {
        "questions": len(rows),
        "first_words_ms_p50": percentile([r["first_words_ms"] for r in rows], 0.5),
        "finished_ms_p50": percentile([r["finished_ms"] for r in rows], 0.5),
        "first_words_earlier_p50": round(percentile(earlier, 0.5), 3),
        "repeated_ms_p50": percentile([r["repeated_ms"] for r in rows], 0.5),
        "repeated_ms_max": max(r["repeated_ms"] for r in rows),
        "repeated_answers_are_the_same": all(
            r["repeated_was_saved"] and r["repeated_is_the_same"] for r in rows
        ),
        "correct_by_code": f"{sum(r['correct_by_code'] for r in rows)}/{len(rows)}",
        "llm_calls_total": sum(r["llm_calls"] for r in rows),
    }
    print(json.dumps(metrics, indent=1))
    config = get_settings().model_dump(include={"llm_model", "llm_fallback_model"})
    content = {
        "kind": "speed", "dataset": "v1_40", "config": config | {"llm_cache": False},
        "metrics": metrics, "questions": rows,
    }  # fmt: skip
    print(f"\nSaved {results.write(f'{args.version}-speed', content)}")


if __name__ == "__main__":
    main()
