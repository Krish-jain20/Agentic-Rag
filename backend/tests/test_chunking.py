import re

import pytest

from app.ingestion.chunking import chunk_page
from app.ingestion.pdf import Page

PAGE = Page(file="a.pdf", page=2, text=" ".join(f"word{i}" for i in range(25)))


def words(text: str) -> list[tuple[int, int]]:
    """A stand-in tokenizer: one token per word."""
    return [m.span() for m in re.finditer(r"\S+", text)]


def test_chunks_have_the_right_size_overlap_and_source() -> None:
    chunks = chunk_page(PAGE, words, size=10, overlap=2)
    assert [len(c.text.split()) for c in chunks] == [10, 10, 9]
    assert chunks[0].text.split()[-2:] == chunks[1].text.split()[:2]
    assert {(c.file, c.page) for c in chunks} == {("a.pdf", 2)}
    assert [c.chunk_id for c in chunks] == ["a.pdf#p2#0", "a.pdf#p2#1", "a.pdf#p2#2"]


def test_no_word_is_lost() -> None:
    chunks = chunk_page(PAGE, words, size=7, overlap=3)
    assert {w for c in chunks for w in c.text.split()} == set(PAGE.text.split())


def test_short_page_is_one_chunk_and_empty_page_is_none() -> None:
    assert len(chunk_page(PAGE, words, size=25, overlap=5)) == 1
    assert chunk_page(Page(file="a.pdf", page=1, text="  \n "), words, size=10, overlap=2) == []


def test_overlap_must_be_smaller_than_size() -> None:
    with pytest.raises(ValueError, match="overlap"):
        chunk_page(PAGE, words, size=5, overlap=5)
