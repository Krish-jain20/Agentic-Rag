"""Prepares the PDFs for the website: page pictures, line positions, cuts and the map of meaning.

Run: make site-pages. Everything it writes comes from the real documents, chunks and vectors.
Needs `pdftoppm` (poppler) and a finished evaluation run named in evals/website.json.
"""

import asyncio
import json
import re
import subprocess
import tempfile
from html import unescape
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.manifold import TSNE

from app.config import get_settings
from app.ingestion.run import build_chunks
from app.retrieval.embedder import LocalEmbedder

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "frontend/public/pages"
SMALL = (200, 283)  # one page in the shared picture
COLUMNS = 10
WORD = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>'
)
PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)


def page_lines(pdf: Path) -> list[list[list[float | str]]]:
    """For every page: [left, top, right, bottom, text] of each line, as a share of the page."""
    html = subprocess.run(  # noqa: S603
        ["pdftotext", "-bbox", str(pdf), "-"],  # noqa: S607
        capture_output=True,
        text=True,
        check=True,  # noqa: S607
    ).stdout
    pages = []
    for width, height, body in PAGE.findall(html):
        rows: list[list[tuple[float, float, float, float, str]]] = []
        for x0, y0, x1, y1, word in WORD.findall(body):
            box = (float(x0), float(y0), float(x1), float(y1), unescape(word))
            if rows and abs(rows[-1][-1][1] - box[1]) < 3:
                rows[-1].append(box)
            else:
                rows.append([box])
        pages.append(
            [
                [
                    round(min(b[0] for b in row) / float(width), 4),
                    round(min(b[1] for b in row) / float(height), 4),
                    round(max(b[2] for b in row) / float(width), 4),
                    round(max(b[3] for b in row) / float(height), 4),
                    " ".join(b[4] for b in row),
                ]
                for row in rows
            ]
        )
    return pages


def top_of(text: str, lines: list[list[float | str]]) -> float:
    """Where a chunk starts on its page. A chunk may start in the middle of a line."""
    start = "".join(text.split())[:24]
    flat, owner = "", []
    for line in lines:
        piece = "".join(str(line[4]).split())
        flat += piece
        owner += [line] * len(piece)
    at = flat.find(start)
    if at < 0:
        raise SystemExit(f"Chunk start not found on its page: {text[:60]!r}")
    return float(owner[at][1])


def spread(points: np.ndarray, gap: float = 0.075, rounds: int = 60) -> np.ndarray:
    """Moves points apart a little, so that no passage hides another one."""
    # Two equal points could not be pushed apart, so every point moves by a hair first
    points = points + np.random.default_rng(7).normal(0, 1e-4, points.shape)
    for _ in range(rounds):
        delta = points[:, None] - points[None]
        delta[..., 1] *= 1.5  # strips are wider than high
        distance = np.linalg.norm(delta, axis=-1)
        push = np.clip(gap - distance, 0, None) / np.maximum(distance, 1e-6)
        np.fill_diagonal(push, 0)
        points += 0.5 * (push[..., None] * delta).sum(1) / np.array([1, 1.5])
    low, high = points.min(0), points.max(0)
    result: np.ndarray = (points - low) / (high - low)
    return result


async def embed(embedder: LocalEmbedder, passages: list[str], questions: list[str]) -> np.ndarray:
    found = [await embedder.embed_query(q) for q in questions]
    return np.array(await embedder.embed_passages(passages) + found)


def main() -> None:
    settings = get_settings()
    embedder = LocalEmbedder(settings.embedding_model, settings.embedding_revision)
    chunks, _, _ = build_chunks(settings, embedder)
    PUBLIC.mkdir(parents=True, exist_ok=True)

    pages: list[dict[str, object]] = []
    lines_of: dict[tuple[str, int], list[list[float | str]]] = {}
    pictures = []
    with tempfile.TemporaryDirectory() as folder:
        for pdf in sorted(Path(settings.documents_dir).glob("*.pdf")):
            target = Path(folder) / pdf.stem
            subprocess.run(["pdftoppm", "-r", "104", "-png", str(pdf), str(target)], check=True)  # noqa: S603, S607
            images = sorted(Path(folder).glob(f"{pdf.stem}-*.png"))
            for number, (image, lines) in enumerate(zip(images, page_lines(pdf), strict=True), 1):
                picture = Image.open(image).convert("RGB")
                picture.save(PUBLIC / f"{pdf.stem}-{number}.webp", quality=72, method=6)
                (PUBLIC / f"{pdf.stem}-{number}.json").write_text(json.dumps(lines))
                pictures.append(picture.resize(SMALL, Image.Resampling.LANCZOS))
                lines_of[pdf.name, number] = lines
                pages.append({"file": pdf.name, "page": number})

    rows = -(-len(pictures) // COLUMNS)
    sheet = Image.new("RGB", (SMALL[0] * COLUMNS, SMALL[1] * rows), "white")
    for i, picture in enumerate(pictures):
        sheet.paste(picture, (i % COLUMNS * SMALL[0], i // COLUMNS * SMALL[1]))
    sheet.save(PUBLIC / "all.webp", quality=70, method=6)

    site = json.loads((ROOT / "evals/website.json").read_text())["examples"]
    saved = json.loads((ROOT / "evals/results" / site["file"]).read_text())["questions"]
    questions = {q["id"]: q["run"]["full_question"] for q in saved if q["id"] in site["ids"]}
    vectors = asyncio.run(embed(embedder, [c.text for c in chunks], list(questions.values())))
    flat = TSNE(perplexity=12, metric="cosine", init="pca", random_state=7).fit_transform(vectors)
    places = spread((flat - flat.min(0)) / (flat.max(0) - flat.min(0))).round(4).tolist()

    index = {(p["file"], p["page"]): i for i, p in enumerate(pages)}
    strips = [
        {
            "id": chunk.chunk_id,
            "page": index[chunk.file, chunk.page],
            # The PDF reader puts the footer first, so a page's first chunk simply starts at the top
            "top": 0
            if chunk.chunk_id.endswith("#0")
            else top_of(chunk.text, lines_of[chunk.file, chunk.page]),
            "at": place,
        }
        for chunk, place in zip(chunks, places, strict=False)
    ]
    data = {
        "pages": pages,
        "strips": strips,
        "questions": dict(zip(questions, places[len(chunks) :], strict=True)),
    }
    (ROOT / "frontend/lib/archive/data.json").write_text(json.dumps(data, indent=1) + "\n")
    print(len(pages), "pages,", len(strips), "passages,", len(questions), "questions")


if __name__ == "__main__":
    main()
