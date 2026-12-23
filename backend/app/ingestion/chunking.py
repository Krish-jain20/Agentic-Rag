"""Fixed-size chunks. A chunk never crosses a page, so its page number is always exact."""

from collections.abc import Callable

from pydantic import BaseModel

from app.ingestion.pdf import Page

# Takes a text, returns the (start, end) character position of every token
TokenSpans = Callable[[str], list[tuple[int, int]]]


class Chunk(BaseModel):
    chunk_id: str
    file: str
    page: int
    text: str
    tokens: int


def chunk_page(page: Page, token_spans: TokenSpans, size: int, overlap: int) -> list[Chunk]:
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    spans = token_spans(page.text)
    chunks: list[Chunk] = []
    for start in range(0, len(spans), size - overlap):
        window = spans[start : start + size]
        chunks.append(
            Chunk(
                chunk_id=f"{page.file}#p{page.page}#{len(chunks)}",
                file=page.file,
                page=page.page,
                # Cut from the original text, so nothing is changed by the tokenizer
                text=page.text[window[0][0] : window[-1][1]],
                tokens=len(window),
            )
        )
        if start + size >= len(spans):
            break
    return chunks
