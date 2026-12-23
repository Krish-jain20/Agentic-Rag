"""The order of work as a LangGraph graph.

    rewrite -> route -> retrieval_agent | code_agent -> check_claims
                     -> out_of_scope

U5 replaces `route` with a planner that can combine agents.
"""

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.code_agent import run_code_agent
from app.agents.models import Answer, Turn
from app.agents.recorder import Recorder
from app.agents.retrieval_agent import run_retrieval_agent
from app.agents.router import Route, choose_route, rewrite_question
from app.agents.verifier import Entailment, verify
from app.config import Settings
from app.llm.client import LLM
from app.retrieval.store import Retriever
from app.sandbox.client import Sandbox

MAX_GRAPH_STEPS = 10  # the longest path has 4 steps; more means a mistake in the graph


class State(TypedDict, total=False):
    question: str
    history: list[Turn]
    recorder: Recorder
    route: Route
    answer: Answer


def build_graph(
    llm: LLM, retriever: Retriever, sandbox: Sandbox, entailment: Entailment, settings: Settings
) -> Any:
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
                llm, retriever, state["question"], settings.top_k, state["recorder"]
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
            )
        }

    async def check_claims(state: State) -> State:
        """An unsupported claim is not removed. It gets a warning that the reader sees."""
        answer, recorder = state["answer"], state["recorder"]
        if not answer.claims:
            return {}
        async with recorder.step("check_claims") as detail:
            verdicts = await verify(
                entailment, settings.nli_limit, state["question"], answer, recorder.run.passages
            )
            detail["verdicts"] = [v.model_dump() for v in verdicts]
        claims = [
            claim.model_copy(update={"supported": v.supported, "warning": v.reason})
            for claim, v in zip(answer.claims, verdicts, strict=True)
        ]
        return {"answer": answer.model_copy(update={"claims": claims})}

    async def out_of_scope(state: State) -> State:
        reason = "This question is not about Quintal Market's documents."
        return {"answer": Answer(outcome="not_enough_evidence", reason=reason)}

    graph = StateGraph(State)
    graph.add_node("rewrite", rewrite)
    graph.add_node("route", route)
    graph.add_node("retrieval_agent", retrieval_agent)
    graph.add_node("code_agent", code_agent)
    graph.add_node("check_claims", check_claims)
    graph.add_node("out_of_scope", out_of_scope)
    graph.add_edge(START, "rewrite")
    graph.add_edge("rewrite", "route")
    graph.add_conditional_edges(
        "route",
        lambda state: state["route"],
        {"retrieval": "retrieval_agent", "code": "code_agent", "out_of_scope": "out_of_scope"},
    )
    graph.add_edge("retrieval_agent", "check_claims")
    graph.add_edge("code_agent", "check_claims")
    graph.add_edge("check_claims", END)
    graph.add_edge("out_of_scope", END)
    return graph.compile()
