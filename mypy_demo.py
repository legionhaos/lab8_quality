"""Демонстрация того, что ловит mypy и что не ловит рантайм.

Этот файл НЕ входит в рабочий проект — он используется только в
Варианте Б, чтобы показать разницу между статической и динамической
проверкой типов.
"""

from __future__ import annotations


def total_debit(records: list[dict[str, str | float]]) -> float:
    """Возвращает суммарный дебит по записям.

    Баг: в теле функции предполагается, что record["debit"] — число,
    но аннотация списка допускает и строки. mypy заметит несоответствие
    при сложении str + float, а Python упадёт только в момент вызова.
    """
    result = 0.0
    for record in records:
        result += record["debit"]  # mypy: Unsupported operand types
    return result


def demo() -> None:
    """Демонстрирует позднее проявление бага типов."""
    good: list[dict[str, str | float]] = [{"debit": 48.5}]
    bad: list[dict[str, str | float]] = [{"debit": "55"}]  # строка вместо числа
    print("good:", total_debit(good))  # работает
    print("bad:", total_debit(bad))  # TypeError: unsupported operand


if __name__ == "__main__":
    demo()
