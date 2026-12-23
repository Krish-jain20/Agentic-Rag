"""The whole system behind one function. The API and the evals both call `ask`."""

from qdrant_client import AsyncQdrantClient

from app.agents.models import Run
from app.agents.recorder import Listener, Recorder
from app.agents.retrieval_agent import run_retrieval_agent
from app.config import Settings
from app.llm.client import LLM, LiteLLMClient
from app.retrieval.embedder import LocalEmbedder
from app.retrieval.store import DenseRetriever, Retriever


class KnowledgeSystem:
    def __init__(self, llm: LLM, retriever: Retriever, top_k: int) -> None:
        self._llm = llm
        self._retriever = retriever
        self._top_k = top_k

    async def ask(self, question: str, listener: Listener | None = None) -> Run:
        recorder = Recorder(question, listener)
        recorder.run.answer = await run_retrieval_agent(
            self._llm, self._retriever, question, self._top_k, recorder
        )
        return recorder.run


def build_retriever(settings: Settings, client: AsyncQdrantClient) -> Retriever:
    embedder = LocalEmbedder(settings.embedding_model, settings.embedding_revision)
    return DenseRetriever(client, settings.collection, embedder)


def build_system(settings: Settings, client: AsyncQdrantClient) -> KnowledgeSystem:
    return KnowledgeSystem(
        LiteLLMClient(settings), build_retriever(settings, client), settings.top_k
    )
