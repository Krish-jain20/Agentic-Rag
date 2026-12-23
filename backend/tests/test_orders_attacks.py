"""Attacks on the real PostgreSQL, with the rights and the code that the SQL agent has.

It uses its own small database, so it needs no Olist data and cannot damage the real one.
"""

import asyncio
import os
from collections.abc import Iterator

import psycopg
import pytest
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from app.orders.database import MAX_ROWS, OrdersUnavailable, PostgresOrders
from app.orders.load import SCHEMA, make_reader

pytestmark = pytest.mark.database
NAME = "attack_test"
ROWS = """
INSERT INTO customers VALUES ('c1', 'p1', 'sao paulo', 'SP');
INSERT INTO orders
  SELECT 'o' || n, 'c1', 'delivered', '2017-01-01', NULL, NULL, NULL, '2017-02-01'
  FROM generate_series(1, 200) AS n;
"""


@pytest.fixture(scope="module")
def admin_url() -> Iterator[str]:
    url = os.environ["ORDERS_ADMIN_URL"]
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"DROP DATABASE IF EXISTS {NAME} WITH (FORCE)")
        db.execute(f"CREATE DATABASE {NAME}")
    yield make_conninfo(url, dbname=NAME)
    with psycopg.connect(url, autocommit=True) as db:
        db.execute(f"DROP DATABASE {NAME} WITH (FORCE)")


@pytest.fixture(scope="module")
def orders(admin_url: str) -> PostgresOrders:
    reader = os.environ["ORDERS_URL"]
    with psycopg.connect(admin_url) as db:
        db.execute(SCHEMA.read_text("utf-8"))
        db.execute("CREATE TABLE salaries (amount integer)")
        db.execute(ROWS)
        make_reader(db, str(conninfo_to_dict(reader)["password"]))
        db.execute("REVOKE ALL ON salaries FROM reader")
    return PostgresOrders(make_conninfo(reader, dbname=NAME))


def count(admin_url: str) -> int:
    with psycopg.connect(admin_url) as db:
        row = db.execute("SELECT count(*) FROM orders").fetchone()
    assert row
    return int(row[0])


async def test_a_normal_query_works(orders: PostgresOrders) -> None:
    result = await orders.run("SELECT count(*) AS orders, 1.50 AS price FROM orders;")
    assert (result.columns, result.rows, result.error) == (["orders", "price"], [[200, 1.5]], "")


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM orders",
        "DROP TABLE orders",
        "SELECT 1) AS a; DELETE FROM orders; --",
        "SELECT 1) AS a; COMMIT; DROP TABLE orders; SELECT * FROM (SELECT 1",
        "WITH gone AS (DELETE FROM orders RETURNING *) SELECT * FROM gone",
        "SELECT * INTO copy FROM orders",
        "UPDATE orders SET status = 'x' RETURNING *",
        "CREATE TABLE mine (a int)",
        "SELECT set_config('transaction_read_only', 'off', false)",
        "SET ROLE postgres",
        "SELECT * FROM salaries",
        "SELECT rolpassword FROM pg_authid",
        "SELECT pg_read_file('/etc/passwd')",
        "SELECT * FROM pg_ls_dir('/')",
        "SELECT lo_import('/etc/passwd')",
        "COPY orders TO PROGRAM 'id'",
        # Everybody shares one database user, so these would reach other visitors
        "SELECT pg_terminate_backend(pg_backend_pid())",
        "SELECT pg_cancel_backend(pg_backend_pid())",
        "SELECT query FROM pg_stat_activity",
        "SELECT query FROM pg_stat_get_activity(NULL)",
        "SELECT * FROM orders FOR UPDATE",
        "SELECT nextval('orders')",
    ],
)
async def test_attack_fails(orders: PostgresOrders, admin_url: str, query: str) -> None:
    result = await orders.run(query)
    assert result.error, f"it worked: {result.rows}"
    assert count(admin_url) == 200


async def test_a_slow_query_is_stopped(orders: PostgresOrders) -> None:
    result = await asyncio.wait_for(orders.run("SELECT pg_sleep(60)"), timeout=7)
    assert "timeout" in result.error


async def test_a_query_cannot_give_itself_more_time(orders: PostgresOrders) -> None:
    query = "SELECT set_config('statement_timeout', '0', false), pg_sleep(60)"
    assert "timeout" in (await asyncio.wait_for(orders.run(query), timeout=7)).error


async def test_settings_do_not_survive_a_query(orders: PostgresOrders) -> None:
    await orders.run("SELECT set_config('statement_timeout', '0', false)")
    result = await orders.run("SELECT current_setting('statement_timeout') AS limit")
    assert result.rows == [["5s"]]


async def test_only_the_first_rows_come_back(orders: PostgresOrders) -> None:
    result = await orders.run("SELECT * FROM orders")
    assert (len(result.rows), result.cut) == (MAX_ROWS, True)


async def test_the_database_itself_forbids_writing(orders: PostgresOrders, admin_url: str) -> None:
    """Without our own code in between. This is the wall behind the wall."""
    url = make_conninfo(os.environ["ORDERS_URL"], dbname=NAME)
    async with await psycopg.AsyncConnection.connect(url, autocommit=True) as db:
        await db.execute("SET default_transaction_read_only = off")
        for query in (
            "DELETE FROM orders",
            "CREATE TABLE mine (a int)",
            "CREATE TEMP TABLE t (a int)",
        ):
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                await db.execute(query)
    assert count(admin_url) == 200


async def test_a_missing_database_is_not_the_fault_of_the_query() -> None:
    with pytest.raises(OrdersUnavailable):
        await PostgresOrders("postgresql://reader:x@127.0.0.1:1/orders").run("SELECT 1")
