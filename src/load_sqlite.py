"""Шаг 3. Загрузить очищенные таблицы в SQLite."""

from __future__ import annotations

import sqlite3

import pandas as pd

from src.config import DATA_CLEAN, DB_PATH, SQL_DIR, ensure_dirs

TABLE_ORDER = [
    "customers",
    "orders",
    "products",
    "sellers",
    "category_translation",
    "order_items",
    "order_payments",
    "order_reviews",
]


def prepare_frame(df: pd.DataFrame) -> pd.DataFrame:
    prepared = df.copy()
    for column in prepared.columns:
        if pd.api.types.is_datetime64_any_dtype(prepared[column]):
            prepared[column] = prepared[column].dt.strftime("%Y-%m-%d %H:%M:%S")
    return prepared.where(pd.notnull(prepared), None)


def main() -> None:
    ensure_dirs()
    print("Шаг 3/5. Загрузка очищенных данных в SQLite")

    schema_sql = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON;")
        connection.executescript(schema_sql)

        for table in TABLE_ORDER:
            csv_path = DATA_CLEAN / f"{table}.csv"
            frame = prepare_frame(pd.read_csv(csv_path))
            frame.to_sql(table, connection, if_exists="append", index=False)
            print(f"  {table}: {len(frame)} строк")

        connection.executescript(
            """
            CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
            CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);
            CREATE INDEX IF NOT EXISTS idx_orders_purchase ON orders(order_purchase_timestamp);
            CREATE INDEX IF NOT EXISTS idx_customers_unique ON customers(customer_unique_id);
            CREATE INDEX IF NOT EXISTS idx_items_order ON order_items(order_id);
            CREATE INDEX IF NOT EXISTS idx_items_product ON order_items(product_id);
            CREATE INDEX IF NOT EXISTS idx_payments_order ON order_payments(order_id);
            """
        )
        connection.commit()

    print(f"База сохранена: {DB_PATH}\n")


if __name__ == "__main__":
    main()
