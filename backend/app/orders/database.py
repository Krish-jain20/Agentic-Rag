"""Runs one SELECT that the model wrote. PostgreSQL enforces the limits, not only this code.

The user `reader` may only read seven tables, for at most 5 seconds. See load.py.
"""

import asyncio
from datetime import date, datetime
from decimal import Decimal
from typing import Protocol

import psycopg
from psycopg import sql
from pydantic import BaseModel

MAX_ROWS = 50
SECONDS = 8  # more than the limit inside the database

Value = str | int | float | bool | None


class QueryResult(BaseModel):
    columns: list[str] = []
    rows: list[list[Value]] = []
    cut: bool = False  # there were more rows
    error: str = ""


class OrdersUnavailable(Exception):
    """The database cannot be reached or holds no orders. Says nothing about the query."""


class OrderDatabase(Protocol):
    async def run(self, query: str) -> QueryResult: ...


def simple(value: object) -> Value:
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else round(float(value), 6)
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, datetime | date):
        return value.isoformat(sep=" ") if isinstance(value, datetime) else value.isoformat()
    if value is None or isinstance(value, str | int | bool):
        return value
    return str(value)


class PostgresOrders:
    def __init__(self, url: str) -> None:
        self._url = url

    async def run(self, query: str) -> QueryResult:
        # As a part of our own SELECT it cannot be a write, and it cannot return a million rows
        one = f"SELECT * FROM (\n{query.strip().rstrip(';')}\n) AS answer LIMIT {MAX_ROWS + 1}"  # noqa: S608
        try:
            async with asyncio.timeout(SECONDS):
                async with await psycopg.AsyncConnection.connect(
                    self._url, connect_timeout=3
                ) as db:
                    await db.set_read_only(True)
                    loaded = await (await db.execute("SELECT to_regclass('orders')")).fetchone()
                    if not loaded or loaded[0] is None:
                        raise OrdersUnavailable("no orders are loaded")
                    try:
                        # Prepared: PostgreSQL then accepts exactly one statement
                        cursor = await db.execute(sql.SQL(one), prepare=True)
                        rows = await cursor.fetchall()
                    except psycopg.Error as error:
                        return QueryResult(error=explain(error))
        except (TimeoutError, psycopg.OperationalError) as error:
            raise OrdersUnavailable(type(error).__name__) from error
        return QueryResult(
            columns=[c.name for c in cursor.description or []],
            rows=[[simple(v) for v in row] for row in rows[:MAX_ROWS]],
            cut=len(rows) > MAX_ROWS,
        )


def explain(error: psycopg.Error) -> str:
    """What the model needs to correct its query."""
    parts = [error.diag.message_primary or type(error).__name__, error.diag.message_hint]
    return " ".join(p for p in parts if p)[:500]
