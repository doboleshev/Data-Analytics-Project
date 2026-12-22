"""Пути проекта и список исходных таблиц."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_CLEAN = ROOT / "data" / "clean"
DB_PATH = ROOT / "db" / "russia_shop.db"
SQL_DIR = ROOT / "sql"
CHARTS_DIR = ROOT / "output" / "charts"
REPORTS_DIR = ROOT / "output" / "reports"
DASHBOARD_PATH = ROOT / "output" / "dashboard.html"

BASE_URL = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets"

# Исходные суммы переводятся в рубли на этапе очистки.
# Курс ЦБ РФ с 19.12.2026: 1 BRL = 14,5749 RUB.
BRL_TO_RUB = 14.5749
CURRENCY = "руб."

# Геолокацию не качаем: файл ~60 МБ и для выбранных метрик не нужен.
DATASETS = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


def ensure_dirs() -> None:
    for path in (DATA_RAW, DATA_CLEAN, DB_PATH.parent, CHARTS_DIR, REPORTS_DIR):
        path.mkdir(parents=True, exist_ok=True)
