"""The whole system behind one function. The API and the evals both call `ask`."""

from typing import Literal

from qdrant_client import AsyncQdrantClient

from app.agents.code_agent import run_code_agent
from app.agents.models import Run
from app.agents.recorder import Listener, Recorder
from app.agents.retrieval_agent import run_retrieval_agent
from app.config import Settings
from app.llm.client import LLM, LiteLLMClient
from app.retrieval.embedder import LocalEmbedder
from app.retrieval.store import DenseRetriever, Retriever
from app.sandbox.client import Sandbox, SocketSandbox


class KnowledgeSystem:
    def __init__(
        self, llm: LLM, retriever: Retriever, sandbox: Sandbox, settings: Settings
    ) -> None:
        self._llm = llm
        self._retriever = retriever
        self._sandbox = sandbox
        self._settings = settings

    async def ask(
        self,
        question: str,
        listener: Listener | None = None,
        agent: Literal["retrieval", "code"] = "retrieval",  # B5 replaces this with the router
    ) -> Run:
        recorder, s = Recorder(question, listener), self._settings
        if agent == "code":
            recorder.run.answer = await run_code_agent(
                self._llm,
                self._retriever,
                self._sandbox,
                question,
                s.top_k,
                s.code_retries,
                recorder,
            )
        else:
            recorder.run.answer = await run_retrieval_agent(
                self._llm, self._retriever, question, s.top_k, recorder
            )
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
