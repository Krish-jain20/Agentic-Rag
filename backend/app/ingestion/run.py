"""Read the PDFs, cut them into chunks, embed them and fill Qdrant.  Run: make ingest"""

import asyncio
import json
import statistics
from pathlib import Path

from qdrant_client import AsyncQdrantClient

from app.config import Settings, get_settings
from app.ingestion.chunking import Chunk, chunk_page
from app.ingestion.pdf import read_pages
from app.retrieval.embedder import LocalEmbedder
from app.retrieval.store import index_chunks

SPECIAL_TOKENS = 2  # the model adds a start and an end token


def report(chunks: list[Chunk], files: int, pages: int) -> dict[str, object]:
    sizes = [c.tokens for c in chunks]
    return {
        "files": files,
        "pages": pages,
        "chunks": len(chunks),
        "tokens_min": min(sizes),
        "tokens_median": statistics.median(sizes),
        "tokens_max": max(sizes),
        "chunks_per_file": {
            f: sum(c.file == f for c in chunks) for f in sorted({c.file for c in chunks})
        },
    }


def build_chunks(settings: Settings, embedder: LocalEmbedder) -> tuple[list[Chunk], int, int]:
    if settings.chunk_tokens + SPECIAL_TOKENS > embedder.max_tokens:
        raise SystemExit(f"Chunks would be cut off: the model reads {embedder.max_tokens} tokens")
    paths = sorted(Path(settings.documents_dir).glob("*.pdf"))
    if not paths:
        raise SystemExit(f"No PDFs in {settings.documents_dir}. Run `make documents` first")
    pages = [page for path in paths for page in read_pages(path)]
    chunks = [
        chunk
        for page in pages
        for chunk in chunk_page(
            page, embedder.token_spans, settings.chunk_tokens, settings.chunk_overlap
        )
    ]
    return chunks, len(paths), len(pages)


async def store(settings: Settings, embedder: LocalEmbedder, chunks: list[Chunk]) -> None:
    client = AsyncQdrantClient(url=settings.qdrant_url, timeout=60)
    try:
        await index_chunks(client, settings.collection, embedder, chunks)
        stored = (await client.count(settings.collection)).count
    finally:
        await client.close()
    if stored != len(chunks):
        raise SystemExit(f"Qdrant holds {stored} chunks, expected {len(chunks)}")


def main() -> None:
    settings = get_settings()
    embedder = LocalEmbedder(settings.embedding_model, settings.embedding_revision)
    chunks, files, pages = build_chunks(settings, embedder)
    asyncio.run(store(settings, embedder, chunks))
    result = report(chunks, files, pages)
    Path(settings.chunk_report).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "chunks_per_file"}))


if __name__ == "__main__":
    main()
