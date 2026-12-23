"""The order of work as a LangGraph graph.

rewrite -> plan -> one agent for each step -> combine -> check_claims
                -> out_of_scope

The agents: retrieval_agent, code_agent, sql_agent.
"""

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.code_agent import run_code_agent
from app.agents.models import Answer, Turn
from app.agents.planner import MAX_PLAN_STEPS, Plan, combine, make_plan, rewrite_question
from app.agents.recorder import Recorder
from app.agents.retrieval_agent import run_retrieval_agent
from app.agents.sql_agent import run_sql_agent
from app.agents.verifier import Entailment, verify
from app.config import Settings
from app.llm.client import LLM
from app.orders.database import OrderDatabase
from app.retrieval.store import Passage, Retriever
from app.sandbox.client import Sandbox

# rewrite, plan, the steps, combine, check_claims. More means a mistake in the graph
MAX_GRAPH_STEPS = MAX_PLAN_STEPS + 5


class State(TypedDict, total=False):
    question: str
    history: list[Turn]
    recorder: Recorder
    plan: Plan
    parts: list[Answer]  # one for each finished step
    answer: Answer


def build_graph(
    llm: LLM,
    retriever: Retriever,
    sandbox: Sandbox,
    entailment: Entailment,
    orders: OrderDatabase,
    settings: Settings,
) -> Any:
    async def rewrite(state: State) -> State:
        return {
            "question": await rewrite_question(
                llm, state["question"], state["history"], state["recorder"]
            )
        }

    async def plan(state: State) -> State:
        return {"plan": await make_plan(llm, state["question"], state["recorder"]), "parts": []}

    def cited(state: State) -> list[Passage]:
        """What earlier steps proved. A later step may build on it."""
        ids = {c.chunk_id for part in state["parts"] for q in part.claims for c in q.citations}
        return [p for p in state["recorder"].run.passages if p.chunk_id in ids]

    async def retrieval_agent(state: State) -> State:
        step = state["plan"].steps[len(state["parts"])]
        part = await run_retrieval_agent(
            llm,
            retriever,
            step.question,
            settings.top_k,
            state["recorder"],
            cited(state),
            settings.search_again,
        )
        return {"parts": [*state["parts"], part]}

    async def code_agent(state: State) -> State:
        step = state["plan"].steps[len(state["parts"])]
        part = await run_code_agent(
            llm,
            retriever,
            sandbox,
            step.question,
            settings.top_k,
            settings.code_retries,
            state["recorder"],
            cited(state),
            settings.search_again,
        )
        return {"parts": [*state["parts"], part]}

    async def sql_agent(state: State) -> State:
        step = state["plan"].steps[len(state["parts"])]
        part = await run_sql_agent(
            llm, orders, step.question, settings.query_retries, state["recorder"], cited(state)
        )
        return {"parts": [*state["parts"], part]}

    async def combine_parts(state: State) -> State:
        return {"answer": combine(state["parts"])}

    def next_node(state: State) -> str:
        steps, done = state["plan"].steps, len(state["parts"])
        if not steps:
            return "out_of_scope"
        return f"{steps[done].agent}_agent" if done < len(steps) else "combine"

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
    graph.add_node("plan", plan)
    graph.add_node("retrieval_agent", retrieval_agent)
    graph.add_node("code_agent", code_agent)
    graph.add_node("sql_agent", sql_agent)
    graph.add_node("combine", combine_parts)
    graph.add_node("check_claims", check_claims)
    graph.add_node("out_of_scope", out_of_scope)
    graph.add_edge(START, "rewrite")
    graph.add_edge("rewrite", "plan")
    for node in ("plan", "retrieval_agent", "code_agent", "sql_agent"):
        graph.add_conditional_edges(
            node,
            next_node,
            ["retrieval_agent", "code_agent", "sql_agent", "combine", "out_of_scope"],
        )
    graph.add_edge("combine", "check_claims")
    graph.add_edge("check_claims", END)
    graph.add_edge("out_of_scope", END)
    return graph.compile()
