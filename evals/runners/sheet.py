"""A CSV for grading answers by hand.  Run: make grading-sheet FILE=2026-12-23-d11753f-base-v1.json

Fill the last two columns with yes or no. The sheet never changes the results file.
"""

import argparse
import csv
import json
from pathlib import Path

from evals.runners.results import RESULTS

OUT = Path(__file__).resolve().parents[1] / "grading"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    args = parser.parse_args()
    questions = json.loads((RESULTS / args.file).read_text("utf-8"))["questions"]
    OUT.mkdir(exist_ok=True)
    path = OUT / args.file.replace(".json", ".csv")
    with path.open("x", encoding="utf-8-sig", newline="") as file:  # never overwrites your grades
        sheet = csv.writer(file)
        sheet.writerow(
            ["id", "question", "expected answer", "answer", "sources", "right by code",
             "correct (yes/no)", "every claim proven by its source (yes/no)"]
        )  # fmt: skip
        for q in questions:
            answer = q["run"]["answer"] or {"claims": [], "reason": q["error"]}
            text = " ".join(c["text"] for c in answer["claims"]) or answer["reason"]
            sources = {f"{s['file']}, page {s['page']}" for c in answer["claims"]
                       for s in c["citations"]}  # fmt: skip
            right = "yes" if q["correct"] else "no"
            sheet.writerow(
                [q["id"], q["question"], q["expected_answer"], text, "\n".join(sorted(sources)),
                 right, "", ""]
            )  # fmt: skip
    print(path)


if __name__ == "__main__":
    main()
