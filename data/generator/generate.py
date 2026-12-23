"""Build the synthetic PDFs and facts.yaml.  Run: make documents

facts.yaml is used only to check answers. It is never given to the system.
"""

import re
import sys
from pathlib import Path

import yaml
from content import DOCS, MISSING
from procedures import PROCEDURES
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Flowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reviews import SEED, build

OUT = Path(__file__).resolve().parents[1] / "documents"
FACT = re.compile(r"\[\[(\w+)\|(.+?)\]\]")
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=7)
CELL = ParagraphStyle("cell", parent=BODY, spaceAfter=0, leading=13, fontSize=9.5)
HEAD = ParagraphStyle("head", parent=BODY, fontName="Helvetica-Bold", fontSize=12.5, spaceBefore=8)
TITLE = ParagraphStyle("title", parent=HEAD, fontSize=18, leading=22, spaceAfter=10)


def plain(text: str) -> str:
    return FACT.sub(r"\2", text)


def table(lines: list[str]) -> Table:
    rows = [[Paragraph(c.strip(), CELL) for c in line.strip().strip("|").split("|")] for line in lines]
    grid = Table(rows, hAlign="LEFT", colWidths=[480 / len(rows[0])] * len(rows[0]))
    grid.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#8a958f")),
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#e6ebe7")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    return grid


def story(title: str, body: str) -> list[Flowable]:
    out: list[Flowable] = [Paragraph(title, TITLE)]
    pending: list[str] = []
    for line in [*plain(body).strip().splitlines(), ""]:
        if line.startswith("|"):
            pending.append(line)
            continue
        if pending:
            out += [table(pending), Spacer(1, 8)]
            pending = []
        if line == "---":
            out.append(PageBreak())
        elif line.startswith("# "):
            out.append(Paragraph(line[2:], HEAD))
        elif line.startswith("- "):
            out.append(Paragraph(line[2:], BODY, bulletText="\u2022"))
        elif line:
            out.append(Paragraph(line, BODY))
    return out


def write_pdf(path: Path, title: str, body: str) -> None:
    def footer(canvas: Canvas, doc: SimpleDocTemplate) -> None:
        canvas.setFont("Helvetica", 8)
        note = "Synthetic document. Quintal Market is a fictional company."
        canvas.drawString(57, 34, f"{note}  Page {doc.page}")

    # invariant=1 removes the creation time, so the same input gives the same file
    pdf = SimpleDocTemplate(
        str(path), pagesize=A4, title=title, author="Synthetic", invariant=1,
        leftMargin=57, rightMargin=57, topMargin=57, bottomMargin=57,
    )  # fmt: skip
    pdf.build(story(title, body), onFirstPage=footer, onLaterPages=footer)


def squash(text: str) -> str:
    return re.sub(r"[\s|]+", "", text)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.pdf"):
        old.unlink()
    facts, problems = [], []
    # strict: every hand-written document must have its procedures page
    docs = {n: (t, f"{b.rstrip()}\n---\n{PROCEDURES[n].strip()}\n") for n, (t, b) in DOCS.items()}
    docs |= build()
    for name, (title, body) in sorted(docs.items()):
        path = OUT / f"{name}.pdf"
        write_pdf(path, title, body)
        pages = [squash(p.extract_text()) for p in PdfReader(path).pages]
        for fact_id, text in FACT.findall(body):
            clean = " | ".join(part.strip() for part in text.split("|"))
            found = [n for n, page in enumerate(pages, start=1) if squash(clean) in page]
            if not found:
                problems.append(f"{fact_id}: not found in {name}")
            facts.append({"id": fact_id, "file": path.name, "page": (found or [0])[0], "text": clean})
        if len(pages) != body.count("\n---\n") + 1:
            problems.append(f"{name}: text ran over to an extra page ({len(pages)} pages)")
    ids = [f["id"] for f in facts]
    problems += [f"duplicate fact id {i}" for i in set(ids) if ids.count(i) > 1]
    header = "# Synthetic. Written by data/generator/generate.py. For checking answers only, never system input.\n"
    data = {"synthetic": True, "seed": SEED, "facts": facts, "deliberately_missing": MISSING}
    (OUT / "facts.yaml").write_text(header + yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    print(f"{len(docs)} PDFs, {len(facts)} facts")
    print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
