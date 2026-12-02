"""Проверка полей и построение записи для расчёта."""

from __future__ import annotations

from typing import TypeGuard

from models import DEBIT_MIN, WATER_MAX, WATER_MIN, RawRecord, WellRecord


def is_number(value: object) -> TypeGuard[int | float]:
    """Распознаёт числа и исключает логические значения."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_record(record: RawRecord) -> WellRecord | str:
    """Возвращает проверенный замер или код первой ошибки."""
    well = record.get("well")
    debit = record.get("debit")
    water = record.get("water")
    if not isinstance(well, str) or not well.strip():
        return "BAD_WELL"
    if not is_number(debit) or not debit >= DEBIT_MIN:
        return "BAD_DEBIT"
    if not is_number(water) or not WATER_MIN <= water <= WATER_MAX:
        return "BAD_WATER"
    return WellRecord(well=well, debit=float(debit), water=float(water))
