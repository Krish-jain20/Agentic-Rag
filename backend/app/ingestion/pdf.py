"""Read PDFs page by page, so every piece of text keeps its page number.

Text that a person cannot see is left out: a hidden instruction would reach the model unnoticed.
"""

import logging
from pathlib import Path
from typing import Any

from pydantic import BaseModel
from pypdf import PageObject, PdfReader, PdfWriter, mult
from pypdf.generic import ContentStream

logger = logging.getLogger(__name__)

SMALLEST = 4  # points. Footnotes have about 6
INVISIBLE = 3  # text render mode of PDF: neither filled nor outlined
WHITE = 0.95  # of 1 in every colour


class Page(BaseModel):
    file: str
    page: int  # starts at 1, like the printed page number
    text: str
    hidden: int = 0  # pieces of text that were left out


def is_white(operator: bytes, values: list[Any]) -> bool | None:
    """None when the operator does not set the colour of text."""
    numbers = [float(v) for v in values if isinstance(v, int | float)]
    if operator in (b"g", b"rg") or (operator in (b"sc", b"scn") and len(numbers) in (1, 3)):
        return bool(numbers) and min(numbers) >= WHITE
    if operator == b"k":
        return max(numbers) <= 1 - WHITE
    return False if operator in (b"cs", b"sc", b"scn") else None


def without_hidden(page: PageObject, reader: PdfReader | PdfWriter) -> int:
    """Removes hidden text from the page and returns how many pieces it had."""
    content = page.get_contents()
    if content is None:
        return 0
    stream = ContentStream(content, reader)
    matrix, text, line = ([1.0, 0, 0, 1, 0, 0] for _ in range(3))
    white, mode, size, leading = False, 0, 0.0, 0.0
    saved: list[tuple[Any, ...]] = []
    keep = []
    hidden = 0

    def shows() -> bool:
        a, b, c, d, x, y = mult(text, matrix)
        height = size * max(abs(a * d - b * c), 0) ** 0.5
        inside = page.mediabox.left <= x <= page.mediabox.right and (
            page.mediabox.bottom <= y <= page.mediabox.top
        )
        return inside and height >= SMALLEST and not white and mode != INVISIBLE

    def new_line(x: float, y: float) -> None:
        nonlocal text, line
        line = mult([1, 0, 0, 1, x, y], line)
        text = line

    for values, operator in stream.operations:
        colour = is_white(operator, values)
        if colour is not None:
            white = colour
        elif operator == b"q":
            saved.append((matrix, white, mode, size, leading))
        elif operator == b"Q" and saved:
            matrix, white, mode, size, leading = saved.pop()
        elif operator == b"cm":
            matrix = mult([float(v) for v in values], matrix)
        elif operator == b"BT":
            text = line = [1.0, 0, 0, 1, 0, 0]
        elif operator == b"Tm":
            text = line = [float(v) for v in values]
        elif operator in (b"Td", b"TD"):
            leading = -float(values[1]) if operator == b"TD" else leading
            new_line(float(values[0]), float(values[1]))
        elif operator == b"TL":
            leading = float(values[0])
        elif operator == b"Tf":
            size = float(values[1])
        elif operator == b"Tr":
            mode = int(values[0])
        elif operator in (b"T*", b"'", b'"'):
            new_line(0, -leading)
        if operator in (b"Tj", b"TJ", b"'", b'"') and not shows():
            hidden += 1
            continue
        keep.append((values, operator))
    if hidden:
        stream.operations = keep
        page.replace_contents(stream)
    return hidden


def read_pages(path: Path) -> list[Page]:
    writer = PdfWriter(clone_from=path)  # a copy in memory, because hidden text is cut out of it
    pages = []
    for number, page in enumerate(writer.pages, start=1):
        hidden = without_hidden(page, writer)
        if hidden:
            logger.warning(
                "%s, page %s: left out %s pieces of hidden text", path.name, number, hidden
            )
        pages.append(Page(file=path.name, page=number, text=page.extract_text(), hidden=hidden))
    return pages
