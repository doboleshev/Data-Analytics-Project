"""Шаг 2. Загрузить CSV в pandas, удалить дубли и заполнить пропуски."""

from __future__ import annotations

import json

import pandas as pd

from src.config import DATA_CLEAN, DATA_RAW, DATASETS, REPORTS_DIR, ensure_dirs
from src.russia_locale import localize_tables


def read_raw(table: str) -> pd.DataFrame:
    return pd.read_csv(DATA_RAW / DATASETS[table])


def save_clean(df: pd.DataFrame, table: str) -> None:
    df.to_csv(DATA_CLEAN / f"{table}.csv", index=False)


def drop_full_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    before = len(df)
    cleaned = df.drop_duplicates().copy()
    return cleaned, before - len(cleaned)


def fill_numeric_median(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    result = df.copy()
    for column in columns:
        if column in result.columns:
            result[column] = result[column].fillna(result[column].median())
    return result


def clean_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["customer_id", "customer_unique_id"]).copy()
    df["customer_city"] = df["customer_city"].fillna("unknown").str.strip().str.lower()
    df["customer_state"] = df["customer_state"].fillna("unknown").str.strip().str.upper()
    df["customer_zip_code_prefix"] = df["customer_zip_code_prefix"].fillna(0).astype(int)
    df = df.drop_duplicates(subset=["customer_id"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["order_id", "customer_id"]).copy()
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for column in date_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce")
    df["order_status"] = df["order_status"].fillna("unknown").str.strip().str.lower()
    df = df.drop_duplicates(subset=["order_id"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_order_items(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["order_id", "product_id", "seller_id"]).copy()
    df["shipping_limit_date"] = pd.to_datetime(df["shipping_limit_date"], errors="coerce")
    df["price"] = df["price"].fillna(0)
    df["freight_value"] = df["freight_value"].fillna(0)
    df = df.drop_duplicates(subset=["order_id", "order_item_id"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_payments(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["order_id"]).copy()
    df["payment_type"] = df["payment_type"].fillna("unknown").str.strip().str.lower()
    df["payment_installments"] = df["payment_installments"].fillna(1).astype(int)
    df["payment_value"] = df["payment_value"].fillna(0)
    df = df.drop_duplicates(subset=["order_id", "payment_sequential"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_reviews(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["review_id", "order_id"]).copy()
    df["review_score"] = df["review_score"].fillna(df["review_score"].median()).astype(int)
    df["review_comment_title"] = df["review_comment_title"].fillna("")
    df["review_comment_message"] = df["review_comment_message"].fillna("")
    df["review_creation_date"] = pd.to_datetime(df["review_creation_date"], errors="coerce")
    df["review_answer_timestamp"] = pd.to_datetime(df["review_answer_timestamp"], errors="coerce")
    # У одного заказа иногда несколько отзывов — оставляем самый свежий.
    df = df.sort_values("review_answer_timestamp").drop_duplicates(subset=["order_id"], keep="last")
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_products(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["product_id"]).copy()
    df["product_category_name"] = df["product_category_name"].fillna("unknown")
    numeric_columns = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ]
    df = fill_numeric_median(df, numeric_columns)
    df = df.drop_duplicates(subset=["product_id"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_sellers(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["seller_id"]).copy()
    df["seller_city"] = df["seller_city"].fillna("unknown").str.strip().str.lower()
    df["seller_state"] = df["seller_state"].fillna("unknown").str.strip().str.upper()
    df["seller_zip_code_prefix"] = df["seller_zip_code_prefix"].fillna(0).astype(int)
    df = df.drop_duplicates(subset=["seller_id"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


def clean_categories(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df, dupes = drop_full_duplicates(df)
    df = df.dropna(subset=["product_category_name"]).copy()
    df["product_category_name_english"] = df["product_category_name_english"].fillna("unknown")
    # Добавляем служебную категорию для товаров без названия категории.
    unknown = pd.DataFrame(
        [{"product_category_name": "unknown", "product_category_name_english": "unknown"}]
    )
    df = pd.concat([df, unknown], ignore_index=True).drop_duplicates(subset=["product_category_name"])
    return df, {"duplicates_removed": dupes, "rows": len(df)}


CLEANERS = {
    "customers": clean_customers,
    "orders": clean_orders,
    "order_items": clean_order_items,
    "order_payments": clean_payments,
    "order_reviews": clean_reviews,
    "products": clean_products,
    "sellers": clean_sellers,
    "category_translation": clean_categories,
}


def main() -> None:
    ensure_dirs()
    print("Шаг 2/5. Очистка данных и локализация под Россию")
    report: dict[str, dict] = {}
    frames: dict[str, pd.DataFrame] = {}

    for table, cleaner in CLEANERS.items():
        raw = read_raw(table)
        cleaned, stats = cleaner(raw)
        frames[table] = cleaned
        stats["raw_rows"] = len(raw)
        report[table] = stats

    frames = localize_tables(frames)

    for table, cleaned in frames.items():
        save_clean(cleaned, table)
        stats = report[table]
        stats["rows"] = len(cleaned)
        stats["missing_after"] = int(cleaned.isna().sum().sum())
        print(
            f"  {table}: {stats['raw_rows']} -> {stats['rows']} строк, "
            f"дублей удалено {stats['duplicates_removed']}, пропусков осталось {stats['missing_after']}"
        )

    report_path = REPORTS_DIR / "cleaning_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Очищенные CSV лежат в data/clean/. Отчёт: {report_path}\n")


if __name__ == "__main__":
    main()
