"""The whole system behind one function. The API and the evals both call `ask`."""

from collections.abc import Sequence

from qdrant_client import AsyncQdrantClient

from app.agents.graph import MAX_GRAPH_STEPS, build_graph
from app.agents.models import Run, Turn
from app.agents.recorder import Listener, Recorder
from app.agents.verifier import Entailment, LocalEntailment
from app.config import Settings
from app.llm.client import LLM, LiteLLMClient
from app.orders.database import OrderDatabase, PostgresOrders
from app.retrieval.build import build_retriever
from app.retrieval.store import Retriever
from app.sandbox.client import Sandbox, SocketSandbox


class KnowledgeSystem:
    def __init__(
        self,
        llm: LLM,
        retriever: Retriever,
        sandbox: Sandbox,
        entailment: Entailment,
        orders: OrderDatabase,
        settings: Settings,
    ) -> None:
        self._graph = build_graph(llm, retriever, sandbox, entailment, orders, settings)

    async def ask(
        self, question: str, history: Sequence[Turn] = (), listener: Listener | None = None
    ) -> Run:
        recorder = Recorder(question, listener)
        state = await self._graph.ainvoke(
            {"question": question, "history": list(history), "recorder": recorder},
            {"recursion_limit": MAX_GRAPH_STEPS},
        )
        recorder.run.full_question = state["question"]
        recorder.run.route = state["plan"].route
        recorder.run.answer = state["answer"]
        return recorder.run


def build_system(settings: Settings, client: AsyncQdrantClient) -> KnowledgeSystem:
    return KnowledgeSystem(
        LiteLLMClient(settings),
        build_retriever(settings, client),
        SocketSandbox(settings.sandbox_socket, settings.sandbox_timeout_seconds),
        LocalEntailment(settings.nli_model, settings.nli_revision),
        PostgresOrders(settings.orders_url.get_secret_value()),
        settings,
    )
