"""Puts the search together from the settings. The API and the evals both use this."""

from qdrant_client import AsyncQdrantClient

from app.config import Settings
from app.retrieval.embedder import LocalEmbedder
from app.retrieval.reranker import LocalScorer, RerankingRetriever
from app.retrieval.store import DenseRetriever, HybridRetriever, Retriever


def build_retriever(settings: Settings, client: AsyncQdrantClient) -> Retriever:
    embedder = LocalEmbedder(settings.embedding_model, settings.embedding_revision)
    first: Retriever
    if settings.search == "dense":
        first = DenseRetriever(client, settings.collection, embedder)
    else:
        first = HybridRetriever(
            client, settings.collection, embedder, settings.search_depth, settings.rrf_k
        )
    if not settings.rerank:
        return first
    scorer = LocalScorer(settings.rerank_model, settings.rerank_revision)
    return RerankingRetriever(first, scorer, settings.rerank_depth)
