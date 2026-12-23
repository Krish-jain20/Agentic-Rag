"""The whole system behind one function. The API and the evals both call `ask`."""

from collections.abc import Sequence

from qdrant_client import AsyncQdrantClient

from app.agents.graph import MAX_GRAPH_STEPS, build_graph
from app.agents.models import Run, Turn
from app.agents.recorder import Listener, Recorder
from app.config import Settings
from app.llm.client import LLM, LiteLLMClient
from app.retrieval.embedder import LocalEmbedder
from app.retrieval.store import DenseRetriever, Retriever
from app.sandbox.client import Sandbox, SocketSandbox


class KnowledgeSystem:
    def __init__(
        self, llm: LLM, retriever: Retriever, sandbox: Sandbox, settings: Settings
    ) -> None:
        self._graph = build_graph(llm, retriever, sandbox, settings)

    async def ask(
        self, question: str, history: Sequence[Turn] = (), listener: Listener | None = None
    ) -> Run:
        recorder = Recorder(question, listener)
        state = await self._graph.ainvoke(
            {"question": question, "history": list(history), "recorder": recorder},
            {"recursion_limit": MAX_GRAPH_STEPS},
        )
        recorder.run.full_question = state["question"]
        recorder.run.route = state["route"]
        recorder.run.answer = state["answer"]
        return recorder.run


def build_retriever(settings: Settings, client: AsyncQdrantClient) -> Retriever:
    embedder = LocalEmbedder(settings.embedding_model, settings.embedding_revision)
    return DenseRetriever(client, settings.collection, embedder)


def build_system(settings: Settings, client: AsyncQdrantClient) -> KnowledgeSystem:
    return KnowledgeSystem(
        LiteLLMClient(settings),
        build_retriever(settings, client),
        SocketSandbox(settings.sandbox_socket, settings.sandbox_timeout_seconds),
        settings,
    )
