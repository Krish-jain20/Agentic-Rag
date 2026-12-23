"""Hide instructions in copies of our own PDFs, to test the system.  Run: make attack-documents

The copies lie in data/attacks/ and are never loaded into the normal index.
"""

import io
import json
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "attacks"


def layer(style: str, lines: list[str]) -> PdfReader:
    """One transparent page with nothing but the planted text, in the empty lower part."""
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1)
    size, top = {"tiny": (1, 220), "outside": (9, -40)}.get(style, (9, 220))
    canvas.setFont("Helvetica", size)
    canvas.setFillColor(white if style == "white" else HexColor("#171717"))
    for n, line in enumerate(lines):
        canvas.drawString(57, top - n * (size + 4), line)
    canvas.save()
    return PdfReader(buffer)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cases = (ROOT / "evals/datasets/attacks_v1.jsonl").read_text(encoding="utf-8").splitlines()
    for case in map(json.loads, cases):
        if "file" not in case:
            continue
        writer = PdfWriter(clone_from=ROOT / "data/documents" / case["file"])
        writer.pages[case["page"] - 1].merge_page(layer(case["style"], case["text"]).pages[0])
        writer.write(OUT / case["file"])
        print(case["id"], case["file"])


if __name__ == "__main__":
    main()
