"""Точка входа: сборка реестра, очистка, агрегация и вывод отчёта."""

from __future__ import annotations

from aggregate import build_clean, summarize
from models import RawRecord
from report import print_report

RAW_RECORDS: list[RawRecord] = [
    {"well": "SK-101", "debit": 48.5, "water": 12.0},
    {"well": "SK-102", "debit": 0.0, "water": 0.0},
    {"well": "SK-103", "debit": 0.0, "water": 8.0},
    {"well": "SK-201", "debit": 96.2, "water": 35.5},
    {"well": "SK-202", "debit": 72.4, "water": 58.0},
    {"well": "SK-301", "debit": 120.0, "water": 61.4},
    {"well": "SK-104", "debit": "55", "water": 8.0},  # дебит строкой
    {"well": "SK-204", "debit": -5.0, "water": 44.0},  # отрицательный дебит
    {"well": "SK-205", "debit": 30.0, "water": 120.0},  # обводнённость > 100
]


def main() -> None:
    """Выполняет полный конвейер обработки и печатает отчёт."""
    clean, errors = build_clean(RAW_RECORDS)
    summary = summarize(clean)
    print_report(summary, errors)


if __name__ == "__main__":
    main()
