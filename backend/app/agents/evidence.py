"""Turns numbered passages into a prompt block, and numbered citations back into sources."""

from pydantic import BaseModel, Field
from pydantic_core import from_json

from app.agents.models import Answer, Citation, Claim
from app.retrieval.store import Passage


class DraftClaim(BaseModel):
    text: str = Field(description="One statement that answers part of the question")
    passages: list[int] = Field(description="Numbers of the passages that prove it")


class DraftAnswer(BaseModel):
    enough_evidence: bool
    claims: list[DraftClaim] = Field(description="Empty when there is not enough evidence")
    missing: str = Field(description="What the passages do not say. Empty when answered")


def draft_claims(unfinished: str) -> list[str]:
    """The claims in an answer that the model is still writing. Not checked yet."""
    try:
        draft = from_json(unfinished, allow_partial="trailing-strings")
    except ValueError:
        return []
    if not isinstance(draft, dict) or draft.get("enough_evidence") is False:
        return []
    claims = draft.get("claims")
    if not isinstance(claims, list):
        return []
    return [c["text"] for c in claims if isinstance(c, dict) and c.get("text")]


def number_passages(passages: list[Passage]) -> str:
    return "\n\n".join(
        f'<passage number="{n}" file="{p.file}" page="{p.page}">\n{p.text}\n</passage>'
        for n, p in enumerate(passages, start=1)
    )


def check_citations(numbers: list[int], passages: list[Passage]) -> None:
    unknown = [n for n in numbers if not 1 <= n <= len(passages)]
    if unknown:
        raise ValueError(f"passages {unknown} do not exist; use 1 to {len(passages)}")


def check_draft(draft: DraftAnswer, passages: list[Passage]) -> None:
    if draft.enough_evidence and not draft.claims:
        raise ValueError("enough_evidence is true but there are no claims")
    for claim in draft.claims:
        if not claim.passages:
            raise ValueError(f"claim without a passage: {claim.text}")
        check_citations(claim.passages, passages)


def to_answer(draft: DraftAnswer, passages: list[Passage]) -> Answer:
    if not draft.enough_evidence:
        return Answer(
            outcome="not_enough_evidence",
            reason=draft.missing or "The documents do not answer this question.",
        )
    claims = []
    for claim in draft.claims:
        cited = [passages[n - 1] for n in dict.fromkeys(claim.passages)]
        claims.append(
            Claim(
                text=claim.text,
                citations=[Citation(chunk_id=p.chunk_id, file=p.file, page=p.page) for p in cited],
            )
        )
    return Answer(outcome="answered", claims=claims)
