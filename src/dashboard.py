"""Собрать HTML-дашборд из KPI, таблиц и графиков."""

from __future__ import annotations

import json

import pandas as pd

from src.config import CHARTS_DIR, CURRENCY, DASHBOARD_PATH, REPORTS_DIR, ensure_dirs

COLUMN_LABELS = {
    "segment": "Сегмент",
    "customers": "Клиенты",
    "customers_pct": "Доля клиентов, %",
    "revenue": f"Выручка, {CURRENCY}",
    "revenue_pct": "Доля выручки, %",
    "avg_customer_value": f"Средняя ценность клиента, {CURRENCY}",
    "avg_frequency": "Средняя частота",
    "avg_recency_days": "Средняя давность, дни",
    "month": "Месяц",
    "orders_count": "Заказы",
    "customers_count": "Клиенты",
    "avg_check": f"Средний чек, {CURRENCY}",
    "category": "Категория",
    "avg_item_price": f"Средняя цена товара, {CURRENCY}",
    "payment_type": "Способ оплаты",
    "payments_count": "Платежи",
    "avg_installments": "Среднее число платежей",
    "state": "Регион",
}

MONEY_COLUMNS = {"revenue", "avg_customer_value", "avg_check", "avg_item_price"}


def money(value: float) -> str:
    return f"{value:,.2f}".replace(",", " ")


def table_html(frame: pd.DataFrame, limit: int | None = None) -> str:
    data = frame.head(limit).copy() if limit else frame.copy()
    for column in data.columns:
        if column in MONEY_COLUMNS:
            data[column] = data[column].map(money)
    data = data.rename(columns=COLUMN_LABELS)
    return data.to_html(index=False, classes="table", border=0, justify="left")


def main() -> None:
    ensure_dirs()
    print("Собираю HTML-дашборд")

    kpi = json.loads((REPORTS_DIR / "kpi_summary.json").read_text(encoding="utf-8"))
    monthly = pd.read_csv(REPORTS_DIR / "monthly_revenue.csv")
    rfm = pd.read_csv(REPORTS_DIR / "rfm_summary.csv")
    categories = pd.read_csv(REPORTS_DIR / "categories.csv")
    payments = pd.read_csv(REPORTS_DIR / "payments.csv")
    states = pd.read_csv(REPORTS_DIR / "states.csv")

    charts = [
        ("Выручка и средний чек", "01_monthly_revenue.png"),
        ("Средний чек по месяцам", "02_avg_check.png"),
        ("Retention после первой покупки", "03_retention_heatmap.png"),
        ("RFM-сегменты", "04_rfm_segments.png"),
        ("Топ категорий", "05_top_categories.png"),
        ("Способы оплаты", "06_payments.png"),
        ("Выручка по регионам", "07_states.png"),
    ]
    charts_html = "\n".join(
        f"""
        <section class="card">
          <h2>{title}</h2>
          <img src="charts/{filename}" alt="{title}">
        </section>
        """
        for title, filename in charts
        if (CHARTS_DIR / filename).exists()
    )

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Аналитика интернет-магазина в России</title>
  <style>
    :root {{
      --bg: #f4f1ea;
      --card: #ffffff;
      --ink: #1d2a33;
      --muted: #5c6b73;
      --accent: #1f4e79;
    }}
    body {{
      margin: 0;
      font-family: "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--ink);
    }}
    header {{
      background: var(--accent);
      color: white;
      padding: 28px 40px;
    }}
    header p {{ margin: 8px 0 0; opacity: 0.9; }}
    main {{ padding: 24px 40px 48px; }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .kpi, .card {{
      background: var(--card);
      border-radius: 14px;
      padding: 18px 20px;
      box-shadow: 0 8px 24px rgba(29, 42, 51, 0.08);
    }}
    .kpi span {{ color: var(--muted); font-size: 13px; }}
    .kpi strong {{ display: block; margin-top: 8px; font-size: 22px; white-space: nowrap; }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 18px;
    }}
    img {{ width: 100%; height: auto; border-radius: 8px; }}
    h2 {{ margin-top: 0; }}
    .table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    .table th, .table td {{
      text-align: left;
      padding: 8px 10px;
      border-bottom: 1px solid #ece7dc;
    }}
    .note {{ color: var(--muted); }}
  </style>
</head>
<body>
  <header>
    <h1>Сквозная аналитика интернет-магазина в России</h1>
    <p>Очистка в pandas, метрики в SQLite, графики в Python. Регионы, оплата и категории приведены к российскому рынку.</p>
  </header>
  <main>
    <div class="kpis">
      <div class="kpi"><span>Выручка, {CURRENCY}</span><strong>{money(kpi["revenue"])}</strong></div>
      <div class="kpi"><span>Заказы</span><strong>{kpi["orders_count"]:,}</strong></div>
      <div class="kpi"><span>Клиенты</span><strong>{kpi["customers_count"]:,}</strong></div>
      <div class="kpi"><span>Средний чек, {CURRENCY}</span><strong>{money(kpi["avg_check"])}</strong></div>
      <div class="kpi"><span>Повторные покупки</span><strong>{kpi["repeat_rate_pct"]}%</strong></div>
    </div>
    <p class="note">Выручка считается по доставленным заказам в рублях. Retention и RFM строятся по уникальному клиенту. География, способы оплаты и категории локализованы под Россию.</p>
    <div class="grid">
      {charts_html}
      <section class="card">
        <h2>RFM-сегменты</h2>
        {table_html(rfm)}
      </section>
      <section class="card">
        <h2>Выручка по месяцам</h2>
        {table_html(monthly)}
      </section>
      <section class="card">
        <h2>Топ категорий</h2>
        {table_html(categories)}
      </section>
      <section class="card">
        <h2>Способы оплаты</h2>
        {table_html(payments)}
      </section>
      <section class="card">
        <h2>Регионы</h2>
        {table_html(states, limit=10)}
      </section>
    </div>
  </main>
</body>
</html>
"""
    DASHBOARD_PATH.write_text(html, encoding="utf-8")
    print(f"Дашборд: {DASHBOARD_PATH}\n")


if __name__ == "__main__":
    main()
