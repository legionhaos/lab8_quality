"""Модульные тесты конвейера обработки замеров скважин и граничных случаев."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from aggregate import build_clean, summarize
from main import RAW_RECORDS, main
from models import AggregateSummary, RawRecord, WellRecord
from report import format_report, print_report
from validators import is_number, validate_record


@pytest.fixture
def sample_records() -> list[RawRecord]:
    """Возвращает копию контрольного набора из 9 замеров."""
    return [dict(item) for item in RAW_RECORDS]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, True),
        (48.5, True),
        (-5.0, True),
        (True, False),
        (False, False),
        ("55", False),
        (None, False),
    ],
)
def test_is_number_rejects_bool_and_non_numbers(value: object, expected: bool) -> None:
    """Проверяет распознавание int/float и исключение bool и строк."""
    assert is_number(value) is expected


@pytest.mark.parametrize(
    ("record", "expected_code"),
    [
        ({"well": "", "debit": 10.0, "water": 10.0}, "BAD_WELL"),
        ({"well": "   ", "debit": 10.0, "water": 10.0}, "BAD_WELL"),
        ({"well": 101, "debit": 10.0, "water": 10.0}, "BAD_WELL"),
        ({"debit": 10.0, "water": 10.0}, "BAD_WELL"),
        ({"well": "SK-101", "debit": "55", "water": 8.0}, "BAD_DEBIT"),
        ({"well": "SK-101", "debit": True, "water": 8.0}, "BAD_DEBIT"),
        ({"well": "SK-101", "debit": -0.1, "water": 8.0}, "BAD_DEBIT"),
        ({"well": "SK-101", "water": 8.0}, "BAD_DEBIT"),
        ({"well": "SK-101", "debit": 10.0, "water": -0.1}, "BAD_WATER"),
        ({"well": "SK-101", "debit": 10.0, "water": 100.1}, "BAD_WATER"),
        ({"well": "SK-101", "debit": 10.0, "water": False}, "BAD_WATER"),
        ({"well": "SK-101", "debit": 10.0}, "BAD_WATER"),
    ],
)
def test_validate_record_error_codes(record: RawRecord, expected_code: str) -> None:
    """Проверяет коды отказа для всех некорректных и граничных записей."""
    assert validate_record(record) == expected_code


def test_validate_record_accepts_boundaries() -> None:
    """Допускает нулевой дебит и обводнённость ровно 0.0 и 100.0."""
    rec_zero = validate_record({"well": "SK-0", "debit": 0, "water": 0})
    rec_hundred = validate_record({"well": "SK-100", "debit": 15.5, "water": 100.0})
    assert rec_zero == WellRecord(well="SK-0", debit=0.0, water=0.0)
    assert rec_hundred == WellRecord(well="SK-100", debit=15.5, water=100.0)


def test_build_clean_and_summarize_reference(
    sample_records: list[RawRecord],
) -> None:
    """Сверяет очистку и агрегацию с эталонными показателями монолита."""
    clean, errors = build_clean(sample_records)
    assert len(clean) + len(errors) == len(sample_records)
    assert errors == ["BAD_DEBIT", "BAD_DEBIT", "BAD_WATER"]

    summary = summarize(clean)
    assert summary["count"] == 6
    assert summary["total_debit"] == pytest.approx(337.1)
    assert summary["avg_water"] == pytest.approx(29.15)


def test_summarize_empty_list_has_no_zero_division() -> None:
    """Пустой список даёт нули без ZeroDivisionError."""
    summary = summarize([])
    assert summary == AggregateSummary(count=0, total_debit=0.0, avg_water=0.0)


def test_format_and_print_report(capsys: pytest.CaptureFixture[str]) -> None:
    """Проверяет форматирование отчёта с отклонёнными записями и без них."""
    summary = AggregateSummary(count=6, total_debit=337.1, avg_water=29.15)
    no_err_text = format_report(summary, [])
    assert "Отклонено записей" not in no_err_text

    print_report(summary, ["BAD_DEBIT", "BAD_WATER"])
    captured = capsys.readouterr().out.strip().splitlines()
    assert captured == [
        "Скважин после очистки: 6",
        "Суммарный дебит: 337.1 м3/сут",
        "Средняя обводнённость: 29.15 %",
        "Отклонено записей: 2 (BAD_DEBIT, BAD_WATER)",
    ]


def test_main_matches_monolith_first_three_lines(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Первые 3 строки модульной программы совпадают с эталонным монолитом."""
    root = Path(__file__).resolve().parent.parent
    monolith_proc = subprocess.run(
        [sys.executable, str(root / "monolith.py")],
        cwd=root,
        check=True,
        text=True,
        capture_output=True,
    )
    monolith_lines = monolith_proc.stdout.strip().splitlines()

    main()
    app_lines = capsys.readouterr().out.strip().splitlines()
    assert app_lines[:3] == monolith_lines
    assert app_lines[3] == "Отклонено записей: 3 (BAD_DEBIT, BAD_DEBIT, BAD_WATER)"


def test_boundary_sk104_fixed(sample_records: list[RawRecord]) -> None:
    """Исправление SK-104 ('55' -> 55.0) даёт 7 принятых и дебит 392.1 (упр. 7)."""
    for row in sample_records:
        if row.get("well") == "SK-104":
            row["debit"] = 55.0
    clean, errors = build_clean(sample_records)
    summary = summarize(clean)
    assert summary["count"] == 7
    assert len(errors) == 2
    assert summary["total_debit"] == pytest.approx(392.1)
    assert round(summary["avg_water"], 2) == 26.13
