"""The order of work as a LangGraph graph.

    rewrite -> route -> retrieval_agent | code_agent | out_of_scope

U5 replaces `route` with a planner that can combine agents.
"""

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.code_agent import run_code_agent
from app.agents.models import Answer, Turn
from app.agents.recorder import Recorder
from app.agents.retrieval_agent import run_retrieval_agent
from app.agents.router import Route, choose_route, rewrite_question
from app.config import Settings
from app.llm.client import LLM
from app.retrieval.store import Retriever
from app.sandbox.client import Sandbox

MAX_GRAPH_STEPS = 10  # the longest path has 3 steps; more means a mistake in the graph


class State(TypedDict, total=False):
    question: str
    history: list[Turn]
    recorder: Recorder
    route: Route
    answer: Answer


def build_graph(llm: LLM, retriever: Retriever, sandbox: Sandbox, settings: Settings) -> Any:
    async def rewrite(state: State) -> State:
        return {
            "question": await rewrite_question(
                llm, state["question"], state["history"], state["recorder"]
            )
        }

    async def route(state: State) -> State:
        return {"route": await choose_route(llm, state["question"], state["recorder"])}

    async def retrieval_agent(state: State) -> State:
        return {
            "answer": await run_retrieval_agent(
                llm,
                retriever,
                state["question"],
                settings.top_k,
                state["recorder"],
                settings.search_again,
            )
        }

    async def code_agent(state: State) -> State:
        return {
            "answer": await run_code_agent(
                llm,
                retriever,
                sandbox,
                state["question"],
                settings.top_k,
                settings.code_retries,
                state["recorder"],
                settings.search_again,
            )
        }

    async def out_of_scope(state: State) -> State:
        reason = "This question is not about Quintal Market's documents."
        return {"answer": Answer(outcome="not_enough_evidence", reason=reason)}

    graph = StateGraph(State)
    graph.add_node("rewrite", rewrite)
    graph.add_node("route", route)
    graph.add_node("retrieval_agent", retrieval_agent)
    graph.add_node("code_agent", code_agent)
    graph.add_node("out_of_scope", out_of_scope)
    graph.add_edge(START, "rewrite")
    graph.add_edge("rewrite", "route")
    graph.add_conditional_edges(
        "route",
        lambda state: state["route"],
        {"retrieval": "retrieval_agent", "code": "code_agent", "out_of_scope": "out_of_scope"},
    )
    for last in ("retrieval_agent", "code_agent", "out_of_scope"):
        graph.add_edge(last, END)
    return graph.compile()
