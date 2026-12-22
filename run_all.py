"""Запуск всего проекта: данные -> очистка -> SQLite -> SQL -> графики -> дашборд."""

from src.clean_data import main as clean_data
from src.dashboard import main as build_dashboard
from src.download_data import main as download_data
from src.load_sqlite import main as load_sqlite
from src.sql_metrics import main as sql_metrics
from src.visualize import main as visualize


def main() -> None:
    print("=" * 64)
    print("Data Analytics Project: сквозная аналитика интернет-магазина в России")
    print("=" * 64)
    download_data()
    clean_data()
    load_sqlite()
    sql_metrics()
    visualize()
    build_dashboard()
    print("Готово. Откройте output/dashboard.html")


if __name__ == "__main__":
    main()
