# Лабораторная работа № 8: Декомпозиция кода, типизация и проверка линтерами

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Trajectory: A + B](https://img.shields.io/badge/Trajectory-A%20%2B%20B-brightgreen.svg)]()
[![ruff](https://img.shields.io/badge/linter-ruff%200.17.6-orange.svg)]()
[![mypy strict](https://img.shields.io/badge/mypy-strict-informational.svg)]()
[![black](https://img.shields.io/badge/code%20style-black-000000.svg)]()

> **Дисциплина:** Программирование и прототипирование ИТ-решений  
> **Направление подготовки:** 09.03.03 Прикладная информатика (Бизнес и системная аналитика)  
> **Студент:** Мусин Тимур Булатович  
> **Группа:** БЦШ02-26-02  
> **Вариант:** А (базовая) + Б (исследовательская траектория), **N = 17**

---

## 1. Описание проекта

Репозиторий содержит рефакторинг монолитного скрипта обработки замеров скважин (`monolith.py`) в модульный, строго типизированный проект (`app/`), настроенный с использованием статического анализа (`ruff`, `flake8`, `mypy --strict`), автоформатирования (`black`), исследовательского эксперимента по статической типизации (`mypy_demo.py`, Вариант Б) и модульных тестов (`pytest`).

### Архитектура и граф зависимостей (DAG)

Каждый модуль решает одну задачу, а граф импортов ацикличен:

```text
app/main.py ──┬──> app/report.py ────┐
              └──> app/aggregate.py ─┴──> app/models.py
                       │                      ▲
                       └──> app/validators.py ┘
```

- `app/models.py` — контракты данных (`RawRecord`, `WellRecord`, `AggregateSummary`) и допустимые границы показателей (`DEBIT_MIN`, `WATER_MIN`, `WATER_MAX`); ни от кого не зависит.
- `app/validators.py` — проверка числовых значений с исключением `bool` (`is_number` с `TypeGuard[int | float]`) и валидация записи (`validate_record`) с возвратом кода причины отказа (`BAD_WELL`, `BAD_DEBIT`, `BAD_WATER`).
- `app/aggregate.py` — разделение записей на валидные и отклонённые (`build_clean`) и расчёт итоговых метрик (`summarize`).
- `app/report.py` — отделение форматирования текста отчёта (`format_report`) от печати в stdout (`print_report`).
- `app/main.py` — входной набор `RAW_RECORDS`, оркестратор `main()` и защищённый запуск через `if __name__ == "__main__":`.

---

## 2. Структура проекта

```text
lab8_quality/
├── app/
│   ├── models.py                    # TypeAlias, TypedDict и границы показателей
│   ├── validators.py                # TypeGuard is_number и validate_record
│   ├── aggregate.py                 # build_clean и summarize
│   ├── report.py                    # format_report и print_report
│   └── main.py                      # Входные данные и точка входа main()
├── tests/
│   └── test_well_registry.py        # 25 модульных и граничных тестов (pytest)
├── monolith.py                      # Исходный эталонный монолит (до рефакторинга)
├── mypy_demo.py                     # Вариант Б: статическая типизация против рантайма
├── pyproject.toml                   # Конфигурация проекта, ruff, mypy и pytest
├── .flake8                          # Конфигурация flake8 (согласована с black)
├── .gitignore                       # Исключения окружения и кэшей анализаторов
├── README.md                        # Документация репозитория
├── REPORT.md                        # Полный отчёт по ЛР № 8 (Вариант А + Б)
└── Отчет_ЛР8_Мусин_ТБ_вар17.docx    # Чистовой отчёт в формате DOCX
```

---

## 3. Быстрый старт и воспроизводимая проверка

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install ruff flake8 black mypy pytest
```

### Запуск эталона и модульной версии

```bash
python monolith.py
python app/main.py
```

Контрольный вывод `python app/main.py`:

```text
Скважин после очистки: 6
Суммарный дебит: 337.1 м3/сут
Средняя обводнённость: 29.15 %
Отклонено записей: 3 (BAD_DEBIT, BAD_DEBIT, BAD_WATER)
```

### Проверка качества кода (цель — код возврата 0 по всем инструментам)

```bash
ruff check app tests
flake8 app tests
black --check app tests
mypy app
mypy tests
pytest -v
```

### Демонстрация Варианта Б (`mypy_demo.py`)

```bash
# Статический анализатор находит потенциальный TypeError до запуска:
mypy mypy_demo.py

# Рантайм падает только в момент передачи строки "55" во второй вызов:
python mypy_demo.py
```

---

## 4. Сводка результатов проверки

| Проверка | Версия инструмента | Область | Результат |
| :--- | :--- | :--- | :--- |
| `python monolith.py` | Python 3.14.8 | Эталон | `6 / 337.1 м3/сут / 29.15 %` |
| `python app/main.py` | Python 3.14.8 | Модули | `6 / 337.1 м3/сут / 29.15 %` + строка отказов |
| `ruff check app` | ruff 0.17.6 | `app/` | `All checks passed!` (код `0`) |
| `flake8 app` | flake8 7.5.0 | `app/` | пустой вывод (код `0`) |
| `black --check app` | black 26.10.1 | `app/` | `5 files would be left unchanged` (код `0`) |
| `mypy app` | mypy 2.4.1 | `app/` | `Success: no issues found in 5 source files` (код `0`) |
| `pytest -v` | pytest 9.2.0 | `tests/` | `25 passed in 0.15s` (код `0`) |
| `mypy mypy_demo.py` | mypy 2.4.1 | Вариант Б | Ошибка на строке 20 (`[operator]`, поймана до запуска) |
