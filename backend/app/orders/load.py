"""Fill PostgreSQL with the Olist CSV files and make the read-only user.  Run: make orders"""

import csv
from collections.abc import Iterable, Iterator
from pathlib import Path

import psycopg
from psycopg import sql

from app.config import get_settings

SCHEMA = Path(__file__).parent / "schema.sql"
READER = "reader"

# table -> file, and the columns of the file in the order of the table
FILES = {
    "customers": ("customers", [
        "customer_id", "customer_unique_id", "customer_city", "customer_state",
    ]),
    "orders": ("orders", [
        "order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]),
    "products": ("products", ["product_id", "product_category_name", "product_weight_g"]),
    "sellers": ("sellers", ["seller_id", "seller_city", "seller_state"]),
    "order_items": ("order_items", [
        "order_id", "order_item_id", "product_id", "seller_id", "price", "freight_value",
    ]),
    "payments": ("order_payments", [
        "order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value",
    ]),
    "reviews": ("order_reviews", ["review_id", "order_id", "review_score", "review_creation_date"]),
}  # fmt: skip


def read(path: Path, columns: list[str]) -> Iterator[list[str | None]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            yield [row[c] or None for c in columns]


def in_english(
    rows: Iterable[list[str | None]], names: dict[str, str]
) -> Iterator[list[str | None]]:
    """Two categories have no translation in the data. They keep their Portuguese name."""
    for product, category, weight in rows:
        yield [product, names.get(category, category) if category else None, weight]


def make_reader(db: psycopg.Connection, password: str) -> None:
    name = sql.Identifier(READER)
    if not db.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", [READER]).fetchone():
        db.execute(sql.SQL("CREATE ROLE {}").format(name))
    limits = (
        "LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 20"
    )
    db.execute(sql.SQL("ALTER ROLE {} " + limits + " PASSWORD {}").format(name, password))
    db.execute(sql.SQL("ALTER ROLE {} SET default_transaction_read_only = on").format(name))
    db.execute(sql.SQL("ALTER ROLE {} SET statement_timeout = '5s'").format(name))
    database = sql.Identifier(db.info.dbname)
    db.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(database))
    db.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
    # All visitors share this user. So a query must not stop the queries of others or read them
    db.execute("REVOKE ALL ON FUNCTION pg_terminate_backend, pg_cancel_backend FROM PUBLIC")
    db.execute("REVOKE ALL ON FUNCTION pg_stat_get_activity FROM PUBLIC")
    db.execute("REVOKE ALL ON pg_stat_activity FROM PUBLIC")
    db.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(database, name))
    db.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(name))
    db.execute(sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA public TO {}").format(name))


def main() -> None:
    settings = get_settings()
    folder = Path(settings.orders_dir)
    if not (folder / "olist_orders_dataset.csv").exists():
        raise SystemExit(f"The Olist CSV files are not in {folder}. See README.md")
    if not settings.orders_admin_url:
        raise SystemExit("ORDERS_ADMIN_URL is not set")
    names = dict(
        csv.reader((folder / "product_category_name_translation.csv").open(encoding="utf-8-sig"))
    )
    password = psycopg.conninfo.conninfo_to_dict(settings.orders_url.get_secret_value())["password"]
    # One transaction: a failed load leaves the old data in place
    with psycopg.connect(settings.orders_admin_url.get_secret_value()) as db:
        for table in reversed(FILES):
            db.execute(sql.SQL("DROP TABLE IF EXISTS {} CASCADE").format(sql.Identifier(table)))
        db.execute(SCHEMA.read_text("utf-8"))
        for table, (file, columns) in FILES.items():
            rows: Iterable[list[str | None]] = read(folder / f"olist_{file}_dataset.csv", columns)
            if table == "products":
                rows = in_english(rows, names)
            count = 0
            with db.cursor().copy(
                sql.SQL("COPY {} FROM STDIN").format(sql.Identifier(table))
            ) as copy:
                for row in rows:
                    copy.write_row(row)
                    count += 1
            print(f"{table}: {count:,} rows")
        make_reader(db, str(password))
    with psycopg.connect(settings.orders_admin_url.get_secret_value(), autocommit=True) as db:
        db.execute("ANALYZE")


if __name__ == "__main__":
    main()
