"""Read PDFs page by page, so every piece of text keeps its page number."""

from pathlib import Path

from pydantic import BaseModel
from pypdf import PdfReader


class Page(BaseModel):
    file: str
    page: int  # starts at 1, like the printed page number
    text: str


def read_pages(path: Path) -> list[Page]:
    return [
        Page(file=path.name, page=number, text=page.extract_text())
        for number, page in enumerate(PdfReader(path).pages, start=1)
    ]
