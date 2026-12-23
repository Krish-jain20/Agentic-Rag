"""Checks the 40 questions against the finished PDFs, not against the generator's own notes."""

import re
from collections import Counter
from pathlib import Path

import pytest
import yaml

from app.ingestion.pdf import read_pages
from evals.runners.dataset import SMOKE_IDS, Case, load

DOCUMENTS = Path(__file__).resolve().parents[2] / "data" / "documents"
CASES = {c.id: c for c in load()}
PRACTICE = load("practice_multi")  # for building only, never part of a score
FACTS = {f["id"]: f for f in yaml.safe_load((DOCUMENTS / "facts.yaml").read_text("utf-8"))["facts"]}


def squash(text: str) -> str:
    return re.sub(r"[\s|]+", "", text)


def page_text(file: str, page: int) -> str:
    return read_pages(DOCUMENTS / file)[page - 1].text


def row(month: int, page: int, label: str) -> list[float]:
    """Numbers of one table row, read from the PDF of a monthly review."""
    path = next(DOCUMENTS.glob(f"REV-2025-{month:02d}_*.pdf"))
    line = re.search(rf"^{label} ((?:R\$ )?\d.*)$", page_text(path.name, page), re.MULTILINE)
    assert line, f"{label} not in {path.name} page {page}"
    return [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", line[1])]


def test_counts_match_the_plan() -> None:
    assert Counter(c.type for c in CASES.values()) == {
        "single_fact": 8, "calculation": 6, "follow_up": 4, "unanswerable": 6, "sql": 6,
        "exact_code": 3, "similar_documents": 2, "multi_part": 3, "old_vs_new": 2,
    }  # fmt: skip
    assert len(load()) == len(CASES) == 40
    assert set(SMOKE_IDS) <= set(CASES) and len(SMOKE_IDS) == 10


@pytest.mark.parametrize("case", [*CASES.values(), *PRACTICE], ids=lambda c: c.id)
def test_case_is_complete_and_its_evidence_is_on_the_named_page(case: Case) -> None:
    assert (case.expected_behaviour == "abstain") == (case.type == "unanswerable")
    assert bool(case.history) == (case.type == "follow_up")
    if case.expected_behaviour == "answer" and case.route != "sql":
        assert case.sources
    if case.expected_behaviour == "answer":
        assert case.numbers or case.must_include  # every answer can be checked by code
    for fact_id in case.facts:
        fact = FACTS[fact_id]
        assert (fact["file"], fact["page"]) in {(s.file, s.page) for s in case.sources}
        assert squash(fact["text"]) in squash(page_text(fact["file"], fact["page"]))


def test_practice_questions_are_not_test_questions() -> None:
    assert not {c.question for c in PRACTICE} & {c.question for c in CASES.values()}
    _, gmv, refund = row(3, 1, "Textiles")
    assert PRACTICE[0].numbers[0].value == pytest.approx(100 * refund / gmv, abs=1e-4)
    share = 100 * 1870 / row(3, 1, "Total")[0]
    assert PRACTICE[4].numbers[1].value == pytest.approx(share, abs=1e-4)


def test_calculated_answers_follow_from_the_pdf_tables() -> None:
    orders, gmv, _ = row(3, 1, "Kitchen")
    _, light_gmv, light_refund = row(6, 1, "Lighting")
    costs = ["Warehouse staff", "Carriers", "Packaging", "Warehouse rent and energy"]
    january, june = row(1, 1, "Total")[1], row(6, 1, "Total")[1]
    chat, email, phone = (row(5, 2, c)[0] for c in ("Chat", "Email", "Phone"))
    sofa_orders, sofa_gmv, _ = row(5, 1, "Furniture")
    expected = {
        "calc-01": gmv / orders,
        "calc-02": 100 * light_refund / light_gmv,
        "calc-03": sum(row(4, 2, c)[0] for c in costs),
        "calc-04": 100 * abs(june - january) / january,
        "calc-05": sum(row(m, 1, "Kitchen")[0] for m in (1, 2, 3)),
        "calc-06": 100 * chat / (chat + email + phone),
        "multi-02": sofa_gmv / sofa_orders,
    }
    for case_id, value in expected.items():
        assert CASES[case_id].numbers[0].value == pytest.approx(value, abs=1e-4), case_id


def test_table_columns_add_up() -> None:
    names = ["Furniture", "Lighting", "Kitchen", "Garden", "Textiles"]
    for month in range(1, 7):
        rows = [row(month, 1, name) for name in names]
        assert [sum(column) for column in zip(*rows, strict=True)] == row(month, 1, "Total")
