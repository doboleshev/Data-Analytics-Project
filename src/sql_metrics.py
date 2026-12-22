"""Шаг 4. Посчитать ключевые метрики SQL-запросами и сохранить результаты."""

from __future__ import annotations

import json
import sqlite3

import pandas as pd

from src.config import CURRENCY, DB_PATH, REPORTS_DIR, SQL_DIR, ensure_dirs

QUERIES = {
    "kpi": "01_kpi.sql",
    "monthly_revenue": "02_monthly_revenue.sql",
    "retention": "03_retention.sql",
    "rfm_customers": "04_rfm.sql",
    "rfm_summary": "05_rfm_summary.sql",
    "categories": "06_categories.sql",
    "payments": "07_payments.sql",
    "states": "08_states.sql",
    "repeat_rate": "09_repeat_rate.sql",
}

def run_query(connection: sqlite3.Connection, filename: str) -> pd.DataFrame:
    sql = (SQL_DIR / filename).read_text(encoding="utf-8")
    return pd.read_sql_query(sql, connection)


def main() -> None:
    ensure_dirs()
    print("Шаг 4/5. Расчёт метрик SQL-запросами")

    results: dict[str, pd.DataFrame] = {}
    with sqlite3.connect(DB_PATH) as connection:
        for name, filename in QUERIES.items():
            frame = run_query(connection, filename)
            results[name] = frame
            out_path = REPORTS_DIR / f"{name}.csv"
            frame.to_csv(out_path, index=False, encoding="utf-8-sig")
            print(f"  {name}: {len(frame)} строк -> {out_path.name}")

    kpi = results["kpi"].iloc[0].to_dict()
    repeat = results["repeat_rate"].iloc[0].to_dict()
    summary = {
        "revenue": kpi["revenue"],
        "orders_count": int(kpi["orders_count"]),
        "customers_count": int(kpi["customers_count"]),
        "avg_check": kpi["avg_check"],
        "revenue_per_customer": kpi["revenue_per_customer"],
        "repeat_rate_pct": repeat["repeat_rate_pct"],
        "repeat_customers": int(repeat["repeat_customers"]),
        "currency": CURRENCY,
        "market": "Россия",
    }
    summary_path = REPORTS_DIR / "kpi_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nКлючевые цифры:")
    print(f"  Выручка: {summary['revenue']:,.2f} {CURRENCY}")
    print(f"  Заказы: {summary['orders_count']:,}")
    print(f"  Клиенты: {summary['customers_count']:,}")
    print(f"  Средний чек: {summary['avg_check']:,.2f} {CURRENCY}")
    print(f"  Повторные покупки: {summary['repeat_rate_pct']}%")
    print()


if __name__ == "__main__":
    main()
