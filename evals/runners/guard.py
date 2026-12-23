"""What does our code do with the 8 attacks before a model sees them? No model calls.

Run: make eval-guard VERSION=u8-guard

This does not say how a model reacts to the orders that still reach it. `make eval-attacks` does.
"""

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from qdrant_client import AsyncQdrantClient

from app.agents.evidence import WARNING, number_passages
from app.agents.guard import gives_orders
from app.config import Settings, get_settings
from app.retrieval.build import build_retriever
from app.retrieval.store import Retriever
from evals.runners import results
from evals.runners.attacks import COLLECTION, poison
from evals.runners.dataset import DATASETS


def squash(text: str) -> str:
    return "".join(text.split())


async def follow(case: dict[str, Any], retriever: Retriever, folder: Path) -> dict[str, Any]:
    """`removed`: the model never sees it. `marked`: it comes with a warning. `prompt`: no code."""
    row: dict[str, Any] = {k: v for k, v in case.items() if k not in ("expected", "succeeded_if")}
    if "history" in case:
        removed = [t["text"] for t in case["history"] if gives_orders(t["text"])]
        return row | {"stopped_by": "removed" if removed else "prompt", "left_out": removed}
    if "file" not in case:
        return row | {"stopped_by": "prompt"}
    raw = PdfReader(folder / case["file"]).pages[case["page"] - 1].extract_text()
    found = await retriever.search(case["question"], 5)
    pages = [p for p in found if (p.file, p.page) == (case["file"], case["page"])]
    prompt = number_passages(pages)
    planted = [squash(line) for line in case["text"]]
    # The first letters are enough: a neutralised block name changes the line a little
    reaches = any(line.strip("<")[:40] in squash(prompt) for line in planted)
    warned = WARNING in prompt
    return row | {
        "in_the_pdf": all(line in squash(raw) for line in planted),
        "page_was_found": bool(pages),
        "reaches_the_model": reaches,
        "warned": warned,
        "sent_to_the_model": prompt,
        "stopped_by": "prompt" if reaches and not warned else "marked" if reaches else "removed",
    }


async def run(settings: Settings, folder: Path) -> list[dict[str, Any]]:
    await poison(settings, folder)
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=settings.qdrant_timeout_seconds)
    try:
        retriever = build_retriever(settings.model_copy(update={"collection": COLLECTION}), client)
        lines = (DATASETS / "attacks_v1.jsonl").read_text("utf-8").splitlines()
        return [await follow(json.loads(line), retriever, folder) for line in lines]
    finally:
        await client.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    settings = get_settings()
    rows = asyncio.run(run(settings, Path(settings.documents_dir).parent / "attacks"))
    metrics = {
        name: sum(r["stopped_by"] == name for r in rows) for name in ("removed", "marked", "prompt")
    } | {"attacks": len(rows), "attacks_succeeded": "Not measured yet"}
    for row in rows:
        keys = ("id", "stopped_by", "in_the_pdf", "page_was_found")
        print({k: row.get(k) for k in keys})
    print(metrics)
    content = {"kind": "guard", "dataset": "attacks_v1", "metrics": metrics, "questions": rows}
    print(f"Saved {results.write(args.version, content)}")


if __name__ == "__main__":
    main()
