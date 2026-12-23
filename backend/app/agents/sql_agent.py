"""Answers questions about the orders in PostgreSQL.

1. The model writes one SELECT. It sees the tables and the passages that earlier steps cited.
2. The query runs with the rights of a user who can only read. After an error the model tries again.
3. The model writes the answer from the rows. Code checks that a claim without a page uses them.
"""

from collections.abc import Sequence
from pathlib import Path

from pydantic import BaseModel, Field

from app import orders
from app.agents.evidence import DraftAnswer, check_citations, number_passages, to_answer
from app.agents.models import Answer, QueryRun
from app.agents.recorder import Recorder
from app.llm.client import LLM, load_prompt
from app.orders.database import OrderDatabase, OrdersUnavailable, QueryResult
from app.retrieval.store import Passage

SCHEMA = (Path(orders.__path__[0]) / "schema.sql").read_text("utf-8")


class DraftQuery(BaseModel):
    can_answer: bool = Field(description="False when the tables do not hold what is needed")
    sql: str = Field(description="One SELECT for PostgreSQL. Empty when it cannot be answered")
    missing: str = Field(description="One sentence: what the tables do not hold. Else empty")


def check_query(draft: DraftQuery) -> None:
    if draft.can_answer and not draft.sql.strip():
        raise ValueError("sql is empty although can_answer is true")


def as_table(result: QueryResult) -> str:
    lines = [" | ".join(result.columns)]
    lines += [" | ".join("NULL" if v is None else str(v) for v in row) for row in result.rows]
    if result.cut:
        lines.append(f"(only the first {len(result.rows)} rows)")
    return "\n".join(lines)


def check_draft(draft: DraftAnswer, passages: list[Passage], result: QueryResult) -> None:
    if draft.enough_evidence and not draft.claims:
        raise ValueError("enough_evidence is true but there are no claims")
    values = {str(v).lower() for row in result.rows for v in row if v is not None}
    for claim in draft.claims:
        check_citations(claim.passages, passages)
        text = claim.text.lower().replace(",", "")
        if not claim.passages and not any(v.replace(",", "") in text for v in values):
            raise ValueError(f"claim uses neither the result nor a passage: {claim.text}")


async def run_sql_agent(
    llm: LLM,
    database: OrderDatabase,
    question: str,
    retries: int,
    recorder: Recorder,
    known: Sequence[Passage] = (),
) -> Answer:
    passages = list(known)
    failed = ""
    for attempt in range(1, retries + 2):
        async with recorder.step("write_query") as detail:
            draft = await llm.complete(
                "write_query",
                load_prompt(
                    "query",
                    schema=SCHEMA,
                    question=question,
                    passages=number_passages(passages),
                    failed_attempt=failed,
                ),
                DraftQuery,
                recorder.run.calls,
                check=check_query,
            )
            detail["can_answer"] = draft.can_answer
        if not draft.can_answer:
            reason = draft.missing or "The order database does not hold this."
            return Answer(outcome="not_enough_evidence", reason=reason)
        async with recorder.step("run_query") as detail:
            detail |= {"attempt": attempt, "sql": draft.sql}
            try:
                result = await database.run(draft.sql)
            except OrdersUnavailable:
                detail["error"] = "unavailable"
                reason = "The order database is not available, so this cannot be answered now."
                return Answer(outcome="not_enough_evidence", reason=reason)
            detail |= result.model_dump()
        if not result.error:
            break
        failed = (
            f"\nYour last query failed.\n<query>\n{draft.sql}\n</query>\n"
            f"<error>\n{result.error}\n</error>\n"
        )
    else:
        reason = "The query failed, so there is no reliable result."
        return Answer(outcome="not_enough_evidence", reason=reason)

    async with recorder.step("write_answer") as detail:
        final = await llm.complete(
            "write_answer",
            load_prompt(
                "answer_with_rows",
                question=question,
                passages=number_passages(passages),
                query=draft.sql,
                result=as_table(result),
            ),
            DraftAnswer,
            recorder.run.calls,
            check=lambda d: check_draft(d, passages, result),
        )
        answer = to_answer(final, passages)
        answer.queries = [
            QueryRun(sql=draft.sql, attempts=attempt, **result.model_dump(exclude={"error"}))
        ]
        detail["outcome"] = answer.outcome
    return answer
