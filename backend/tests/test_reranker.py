from app.retrieval.reranker import RerankingRetriever
from app.retrieval.store import Passage


def passage(name: str) -> Passage:
    return Passage(chunk_id=name, file=f"{name}.pdf", page=1, text=name, score=0.5)


class FakeSearch:
    def __init__(self, names: list[str]) -> None:
        self.names = names
        self.asked_for = 0

    async def search(self, query: str, k: int) -> list[Passage]:
        self.asked_for = k
        return [passage(n) for n in self.names[:k]]


class LongestFirst:
    async def score(self, question: str, texts: list[str]) -> list[float]:
        return [float(len(t)) for t in texts]


async def test_best_passage_moves_up_from_below_the_cut() -> None:
    first = FakeSearch(["a", "bb", "c", "dddd"])
    found = await RerankingRetriever(first, LongestFirst(), depth=4).search("?", k=2)
    assert first.asked_for == 4
    assert [(p.chunk_id, p.score) for p in found] == [("dddd", 4.0), ("bb", 2.0)]


async def test_equal_scores_keep_the_order_of_the_first_search() -> None:
    found = await RerankingRetriever(FakeSearch(["b", "a"]), LongestFirst(), 4).search("?", k=2)
    assert [p.chunk_id for p in found] == ["b", "a"]


async def test_nothing_found_stays_nothing() -> None:
    assert await RerankingRetriever(FakeSearch([]), LongestFirst(), 4).search("?", k=2) == []
