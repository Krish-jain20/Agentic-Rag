from collections.abc import Sequence

from app.agents.models import Answer, Citation, Claim, CodeResult
from app.agents.verifier import READ, closest, verify, windows
from tests.fakes import passage

PASSAGES = [
    passage(1, "Opened items: 10 days.\nLamps are fragile."),
    passage(2, "Meals R$ 1,300.50"),
]


class SameWords:
    """Entailed when the claim stands in the premise word for word."""

    def __init__(self) -> None:
        self.asked = 0

    async def entails(self, pairs: Sequence[tuple[str, str]]) -> list[float]:
        self.asked += len(pairs)
        return [float(claim in premise) for premise, claim in pairs]


def answer(*claims: tuple[str, int], output: str | None = None) -> Answer:
    return Answer(
        outcome="answered",
        claims=[
            Claim(text=t, citations=[Citation(chunk_id=f"a.pdf#p{n}#0", file="a.pdf", page=n)])
            for t, n in claims
        ],
        calculation=CodeResult(code="", output=output, attempts=1, inputs=[]) if output else None,
    )


async def test_claim_is_compared_only_with_the_passage_it_names() -> None:
    claims = answer(("Lamps are fragile.", 1), ("Lamps are fragile.", 2))
    verdicts = await verify(SameWords(), 0.5, "?", claims, PASSAGES)
    assert [v.supported for v in verdicts] == [True, False]


async def test_number_that_stands_nowhere_is_caught_without_the_model() -> None:
    model = SameWords()
    verdicts = await verify(model, 0.5, "?", answer(("Opened items: 14 days.", 1)), PASSAGES)
    assert (verdicts[0].supported, verdicts[0].reason) == (False, "14 is not in the source")
    assert model.asked == 0


async def test_numbers_match_with_thousands_separators_and_from_the_question() -> None:
    claims = answer(("Meals R$ 1300.5", 2))
    verdict = (await verify(SameWords(), 0.0, "In 2025?", claims, PASSAGES))[0]
    assert verdict.supported
    assert (await verify(SameWords(), 0.0, "In 2025?", answer(("2025", 1)), PASSAGES))[0].supported


async def test_calculated_claim_needs_its_number_in_the_program_output() -> None:
    right = await verify(SameWords(), 0.5, "?", answer(("Sum 42", 1), output="42"), PASSAGES)
    wrong = await verify(SameWords(), 0.5, "?", answer(("Sum 43", 1), output="42"), PASSAGES)
    assert (right[0].supported, wrong[0].supported) == (True, False)


async def test_number_from_the_page_is_no_calculated_result() -> None:
    model = SameWords()
    verdict = (await verify(model, 0.5, "?", answer(("Sum 10", 1), output="42"), PASSAGES))[0]
    assert not verdict.supported
    assert model.asked > 0


async def test_checker_sees_the_name_of_the_document() -> None:
    old = passage(1, "Shipping is free from R$ 199.", file="shipping-policy-2023.pdf")
    claims = [
        Claim(
            text="shipping policy 2023. Shipping is free from R$ 199.",
            citations=[Citation(chunk_id=old.chunk_id, file=old.file, page=1)],
        )
    ]
    verdicts = await verify(SameWords(), 0.5, "?", Answer(outcome="answered", claims=claims), [old])
    assert verdicts[0].supported


def test_windows_join_cut_lines_and_hold_every_sentence_alone_and_together() -> None:
    line = "This sentence is so long that the page cuts it before it has reached its very own"
    assert windows(f"{line}\nend. Two is here. Three is here.") == [
        f"{line} end.",
        "Two is here.",
        "Three is here.",
        f"{line} end. Two is here.",
        "Two is here. Three is here.",
        f"{line} end. Two is here. Three is here.",
    ]
    assert windows("Short.") == ["Short."]


def test_only_the_closest_parts_are_read() -> None:
    parts = [f"Rule {n} about parcels." for n in range(20)] + ["Lamps are fragile."]
    chosen = closest(parts, "Lamps are very fragile.")
    assert (chosen[0], len(chosen)) == ("Lamps are fragile.", READ)


async def test_claim_that_stands_word_for_word_needs_no_model() -> None:
    model = SameWords()
    verdict = (await verify(model, 2.0, "?", answer(("lamps are  fragile", 1)), PASSAGES))[0]
    assert (verdict.supported, model.asked) == (True, 0)
