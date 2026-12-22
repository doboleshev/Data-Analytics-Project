"""Шаг 5. Визуализация метрик с помощью Matplotlib и Seaborn."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import CHARTS_DIR, CURRENCY, REPORTS_DIR, ensure_dirs

plt.rcParams["font.family"] = "Segoe UI"
plt.rcParams["axes.unicode_minus"] = False
sns.set_theme(style="whitegrid", font="Segoe UI")


def save_chart(fig: plt.Figure, filename: str) -> None:
    path = CHARTS_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  график: {path.name}")


def plot_monthly_revenue(monthly: pd.DataFrame) -> None:
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.plot(monthly["month"], monthly["revenue"], marker="o", color="#1f4e79", label="Выручка")
    ax1.set_title("Выручка по месяцам")
    ax1.set_xlabel("Месяц")
    ax1.set_ylabel(f"Выручка, {CURRENCY}")
    ax1.tick_params(axis="x", rotation=45)

    ax2 = ax1.twinx()
    ax2.plot(monthly["month"], monthly["avg_check"], marker="s", color="#c47b17", label="Средний чек")
    ax2.set_ylabel(f"Средний чек, {CURRENCY}")

    lines = ax1.get_lines() + ax2.get_lines()
    ax1.legend(lines, [line.get_label() for line in lines], loc="upper left")
    save_chart(fig, "01_monthly_revenue.png")


def plot_avg_check(monthly: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.barplot(data=monthly, x="month", y="avg_check", color="#2a9d8f", ax=ax)
    ax.set_title("Средний чек по месяцам")
    ax.set_xlabel("Месяц")
    ax.set_ylabel(f"Средний чек, {CURRENCY}")
    ax.tick_params(axis="x", rotation=45)
    save_chart(fig, "02_avg_check.png")


def plot_retention(retention: pd.DataFrame) -> None:
    heatmap_data = retention.pivot(index="cohort_month", columns="month_index", values="retention_pct")
    cohort_sizes = retention.drop_duplicates("cohort_month").set_index("cohort_month")["cohort_customers"]
    # Месяц 0 всегда равен 100%, а крошечные когорты дают случайные 100% возврата.
    month_columns = [column for column in heatmap_data.columns if 1 <= column <= 12]
    heatmap_data = heatmap_data.loc[:, month_columns]
    heatmap_data = heatmap_data.loc[cohort_sizes.reindex(heatmap_data.index).fillna(0) >= 100]
    vmax = max(1.0, float(heatmap_data.max().max(skipna=True)))

    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(
        heatmap_data,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        vmin=0,
        vmax=vmax,
        ax=ax,
        cbar_kws={"label": "Retention, %"},
    )
    ax.set_title("Retention после первой покупки, %")
    ax.set_xlabel("Месяц жизни когорты")
    ax.set_ylabel("Месяц первой покупки")
    save_chart(fig, "03_retention_heatmap.png")


def plot_rfm(rfm_summary: pd.DataFrame) -> None:
    ordered = rfm_summary.sort_values("customers", ascending=False)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    sns.barplot(data=ordered, x="customers", y="segment", color="#1f4e79", ax=axes[0])
    axes[0].set_title("Клиенты по RFM-сегментам")
    axes[0].set_xlabel("Число клиентов")
    axes[0].set_ylabel("")

    sns.barplot(data=ordered, x="revenue", y="segment", color="#c47b17", ax=axes[1])
    axes[1].set_title("Выручка по RFM-сегментам")
    axes[1].set_xlabel(f"Выручка, {CURRENCY}")
    axes[1].set_ylabel("")

    save_chart(fig, "04_rfm_segments.png")


def plot_categories(categories: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(11, 6))
    ordered = categories.sort_values("revenue", ascending=True)
    sns.barplot(data=ordered, x="revenue", y="category", color="#264653", ax=ax)
    ax.set_title("Топ-15 категорий по выручке")
    ax.set_xlabel(f"Выручка, {CURRENCY}")
    ax.set_ylabel("")
    save_chart(fig, "05_top_categories.png")


def plot_payments(payments: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=payments, x="payment_type", y="revenue", color="#e76f51", ax=ax)
    ax.set_title("Выручка по способам оплаты")
    ax.set_xlabel("Способ оплаты")
    ax.set_ylabel(f"Выручка, {CURRENCY}")
    save_chart(fig, "06_payments.png")


def plot_states(states: pd.DataFrame) -> None:
    top_states = states.head(10).sort_values("revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.barplot(data=top_states, x="revenue", y="state", color="#457b9d", ax=ax)
    ax.set_title("Топ-10 регионов по выручке")
    ax.set_xlabel(f"Выручка, {CURRENCY}")
    ax.set_ylabel("")
    save_chart(fig, "07_states.png")


def main() -> None:
    ensure_dirs()
    print("Шаг 5/5. Визуализация результатов")

    monthly = pd.read_csv(REPORTS_DIR / "monthly_revenue.csv")
    retention = pd.read_csv(REPORTS_DIR / "retention.csv")
    rfm_summary = pd.read_csv(REPORTS_DIR / "rfm_summary.csv")
    categories = pd.read_csv(REPORTS_DIR / "categories.csv")
    payments = pd.read_csv(REPORTS_DIR / "payments.csv")
    states = pd.read_csv(REPORTS_DIR / "states.csv")

    plot_monthly_revenue(monthly)
    plot_avg_check(monthly)
    plot_retention(retention)
    plot_rfm(rfm_summary)
    plot_categories(categories)
    plot_payments(payments)
    plot_states(states)
    print(f"Графики сохранены в {CHARTS_DIR}\n")


if __name__ == "__main__":
    main()
