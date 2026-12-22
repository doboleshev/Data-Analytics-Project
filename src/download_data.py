"""Шаг 1. Скачать исходные CSV учебного датасета интернет-магазина."""

from __future__ import annotations

import urllib.request

from src.config import BASE_URL, DATA_RAW, DATASETS, ensure_dirs


def download_file(filename: str) -> None:
    destination = DATA_RAW / filename
    if destination.exists() and destination.stat().st_size > 0:
        print(f"  уже есть: {filename}")
        return

    url = f"{BASE_URL}/{filename}"
    print(f"  скачиваю: {filename}")
    urllib.request.urlretrieve(url, destination)
    size_mb = destination.stat().st_size / (1024 * 1024)
    print(f"  готово: {filename} ({size_mb:.1f} МБ)")


def main() -> None:
    ensure_dirs()
    print("Шаг 1/5. Загрузка исходных CSV")
    for filename in DATASETS.values():
        download_file(filename)
    print("Сырые CSV лежат в data/raw/\n")


if __name__ == "__main__":
    main()
