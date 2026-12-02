"""Типы входных данных, проверенного замера и сводки."""

from __future__ import annotations

from typing import TypeAlias, TypedDict

RawRecord: TypeAlias = dict[str, object]
DEBIT_MIN = 0.0
WATER_MIN = 0.0
WATER_MAX = 100.0


class WellRecord(TypedDict):
    """Замер после проверки полей."""

    well: str
    debit: float
    water: float


class AggregateSummary(TypedDict):
    """Три показателя для отчёта."""

    count: int
    total_debit: float
    avg_water: float
