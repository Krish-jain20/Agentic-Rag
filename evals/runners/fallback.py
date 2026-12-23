"""One real question while the main model never answers. With and without the backup model.

Run: make eval-fallback VERSION=u7

The broken main model is a small server on this machine that takes every request and stays silent.
Our own code, the HTTP request and the timeout are real, and so is the backup model.
"""

import argparse
import asyncio
import os
import time
from typing import Any

from pydantic import SecretStr
from qdrant_client import AsyncQdrantClient

from app.agents.models import Run
from app.agents.system import build_system
from app.agents.trace import total_ms, trace
from app.config import Settings, get_settings
from app.llm.client import LLMError
from evals.runners import results
from evals.runners.dataset import load
from evals.runners.grading import grade

BROKEN = "openai/main-model-that-never-answers"
CASE = "fact-01"


class SilentServer:
    def __init__(self) -> None:
        self.requests = 0

    async def handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        await reader.readline()
        self.requests += 1
        await reader.read()  # until the other side gives up
        writer.close()


async def ask(settings: Settings, silent: SilentServer) -> dict[str, Any]:
    case = next(c for c in load() if c.id == CASE)
    before = silent.requests
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_seconds)
    system = build_system(settings, client)
    start = time.perf_counter()
    run, error = Run(question=case.question), None
    try:
        run = await system.ask(case.question)
    except LLMError as problem:
        error = str(problem)
    seconds = time.perf_counter() - start
    await client.close()
    steps = trace(run)
    return {
        "main_model": settings.llm_model,
        "backup_model": settings.llm_fallback_model or None,
        "timeout_seconds": settings.llm_timeout_seconds,
        "answered": error is None,
        "correct_by_code": grade(case, run.answer)["correct"] if run.answer else False,
        "error": error,
        "total_ms": total_ms(steps) if error is None else round(seconds * 1000, 1),
        "requests_to_the_broken_model": silent.requests - before,
        "steps": [s.model_dump() for s in steps],
        "run": run.model_dump(),
    }


async def measure() -> dict[str, Any]:
    silent = SilentServer()
    server = await asyncio.start_server(silent.handle, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    os.environ["OPENAI_BASE_URL"] = os.environ["OPENAI_API_BASE"] = f"http://127.0.0.1:{port}"
    broken = get_settings().model_copy(
        update={"llm_model": BROKEN, "openai_api_key": SecretStr("not-needed"), "llm_cache": False}
    )
    # As it was before U7
    alone = {"llm_fallback_model": "", "llm_retries": 2, "llm_timeout_seconds": 30}
    after = await ask(broken, silent)
    before = await ask(broken.model_copy(update=alone), silent)
    server.close()
    return {"before": before, "after": after}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    runs = asyncio.run(measure())
    for name, run in runs.items():
        print(name, {k: v for k, v in run.items() if k not in ("steps", "run")})
        print(
            "   ",
            [
                (t["model"], t["problem"], t["latency_ms"])
                for c in run["run"]["calls"]
                for t in c["tries"]
            ],
        )
    content = {"kind": "fallback", "dataset": "v1_40", "question": CASE, **runs}
    print(f"\nSaved {results.write(f'{args.version}-fallback', content)}")


if __name__ == "__main__":
    main()
