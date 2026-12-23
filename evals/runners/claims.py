"""Does the claim check work? Runs it on saved answers, so no LLM call is needed.

Run: make eval-claims FILE=2026-12-23-d11753f-base-v1.json VERSION=u4

A checker that says "fine" to everything looks perfect on true claims. So every claim is also
tested in two wrong versions, which code makes from the saved run:
- wrong page: the same claim, citing the best retrieved passage of another document
- wrong number: one number of the claim replaced by another number from the cited passage
"""

import argparse
import asyncio
import json
import re
import statistics
import time
from typing import Any

from app.agents.models import Answer, Citation, Claim, Run
from app.agents.verifier import NUMBER, LocalEntailment, Verdict, numbers, verify
from app.config import get_settings
from evals.runners import results


def wrong_page(run: Run, claim: Claim) -> Claim | None:
    cited = {c.file for c in claim.citations}
    other = next((p for p in run.passages if p.file not in cited), None)
    if other is None:
        return None
    citation = Citation(chunk_id=other.chunk_id, file=other.file, page=other.page)
    return claim.model_copy(update={"citations": [citation]})


def wrong_number(run: Run, claim: Claim) -> Claim | None:
    texts = {p.chunk_id: p.text for p in run.passages}
    found = NUMBER.search(claim.text)
    if not found:
        return None
    own = numbers(claim.text)
    cited = " ".join(texts[c.chunk_id] for c in claim.citations)
    # The closest other number is the most believable mistake
    value = float(found[0].replace(",", ""))
    others = [n for n in NUMBER.findall(cited) if float(n.replace(",", "")) not in own]
    if not others:
        return None
    swap = min(others, key=lambda n: abs(float(n.replace(",", "")) - value))
    text = re.sub(re.escape(found[0]), swap, claim.text, count=1)
    return claim.model_copy(update={"text": text})


async def check(model: LocalEntailment, limit: float, run: Run, claim: Claim) -> Verdict:
    calculation = run.answer.calculation if run.answer else None
    answer = Answer(outcome="answered", claims=[claim], calculation=calculation)
    return (await verify(model, limit, run.full_question, answer, run.passages))[0]


async def score(model: LocalEntailment, limit: float, saved: list[Any]) -> list[dict[str, Any]]:
    rows = []
    for question in saved:
        run = Run.model_validate(question["run"])
        for claim in run.answer.claims if run.answer else []:
            versions = {"original": claim, "wrong_number": wrong_number(run, claim)}
            if not (run.answer and run.answer.calculation):
                # A calculated number does not depend on the page, so only read claims get this
                versions["wrong_page"] = wrong_page(run, claim)
            for kind, version in versions.items():
                if version:
                    start = time.perf_counter()
                    verdict = await check(model, limit, run, version)
                    seconds = time.perf_counter() - start
                    rows.append(
                        {
                            "id": question["id"],
                            "kind": kind,
                            "claim": version.text,
                            "source": [f"{c.file} page {c.page}" for c in version.citations],
                            **verdict.model_dump(),
                            "latency_ms": round(seconds * 1000, 1),
                        }
                    )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="results file with saved answers")
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    settings = get_settings()
    saved = json.loads((results.RESULTS / args.file).read_text("utf-8"))["questions"]
    model = LocalEntailment(settings.nli_model, settings.nli_revision)
    rows = asyncio.run(score(model, settings.nli_limit, saved))

    def flagged(kind: str) -> str:
        group = [r for r in rows if r["kind"] == kind]
        return f"{sum(not r['supported'] for r in group)}/{len(group)}"

    metrics = {
        "saved_claims_flagged": flagged("original"),
        "wrong_page_caught": flagged("wrong_page"),
        "wrong_number_caught": flagged("wrong_number"),
        # Only claims that the model read. The number check alone takes no measurable time
        "latency_ms_per_claim_p50": statistics.median(
            r["latency_ms"] for r in rows if r["entailment"] is not None
        ),
    }
    for key, value in metrics.items():
        print(f"{key}: {value}")
    for row in rows:
        if row["supported"] == (row["kind"] != "original"):
            print(f"  LOOK {row['kind']} {row['id']} {row['entailment']} {row['claim'][:110]}")
    config = settings.model_dump(include={"nli_model", "nli_revision", "nli_limit"})
    content = {"kind": "claims", "dataset": "v1_40", "answers_from": args.file, "config": config}
    path = results.write(f"{args.version}-claims", content | {"metrics": metrics, "claims": rows})
    print(f"\nSaved {path}")


if __name__ == "__main__":
    main()
