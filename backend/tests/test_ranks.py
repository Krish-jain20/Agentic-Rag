from app.retrieval.store import Passage
from evals.runners.ranks import follow


def passage(name: str, score: float) -> Passage:
    return Passage(chunk_id=name, file=f"{name}.pdf", page=1, text=name, score=score)


class TwoLists:
    async def lists(self, query: str, k: int) -> list[list[Passage]]:
        return [[passage("a", 0.9), passage("b", 0.8)], [passage("b", 7.0), passage("c", 3.0)]]


class LikesC:
    async def score(self, question: str, texts: list[str]) -> list[float]:
        return [5.0 if t == "c" else 0.0 for t in texts]


async def test_every_list_keeps_its_own_order() -> None:
    row = await follow("q", ["c", "b"], TwoLists(), LikesC(), rrf_k=60, depth=10, keep=2)
    assert [p["chunk_id"] for p in row["dense"]] == ["a", "b"]
    assert [p["chunk_id"] for p in row["merged"]] == ["b", "a", "c"]
    assert [p["chunk_id"] for p in row["reranked"]] == ["c", "b", "a"]
    assert row["same_as_recorded"]
    assert set(row["passages"]) == {"a", "b", "c"}
