"""Очистка набора замеров и расчёт сводки."""

from __future__ import annotations

from models import AggregateSummary, RawRecord, WellRecord
from validators import validate_record


def build_clean(records: list[RawRecord]) -> tuple[list[WellRecord], list[str]]:
    """Разделяет замеры и коды ошибок, сохраняя исходный порядок."""
    clean: list[WellRecord] = []
    errors: list[str] = []
    for record in records:
        result = validate_record(record)
        if isinstance(result, str):
            errors.append(result)
        else:
            clean.append(result)
    return clean, errors


def summarize(records: list[WellRecord]) -> AggregateSummary:
    """Считает число замеров, общий дебит и среднюю обводнённость."""
    count = len(records)
    total_debit = sum((row["debit"] for row in records), 0.0)
    total_water = sum((row["water"] for row in records), 0.0)
    return AggregateSummary(
        count=count,
        total_debit=total_debit,
        avg_water=total_water / count if count else 0.0,
    )
