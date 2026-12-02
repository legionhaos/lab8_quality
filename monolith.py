"""Монолитный скрипт: обработка замеров скважин (намеренно не идеален).

До рефакторинга. Здесь всё смешано в одном файле, без аннотаций типов,
без докстрингов, с дублированием и логикой в глобальной области видимости.
"""

data = [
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

# проверка вручную, прямо в цикле
clean = []
for row in data:
    if not isinstance(row["debit"], (int, float)):
        continue  # пропускаем невалидный дебит
    if row["debit"] < 0:
        continue
    if not isinstance(row["water"], (int, float)):
        continue
    if not (0 <= row["water"] <= 100):
        continue
    clean.append(row)

# агрегация вручную
total_debit = 0.0
total_water = 0.0
count = 0
for row in clean:
    total_debit += row["debit"]
    total_water += row["water"]
    count += 1
avg_water = total_water / count if count else 0.0

print("Скважин после очистки:", count)
print("Суммарный дебит:", total_debit, "м3/сут")
print("Средняя обводнённость:", round(avg_water, 2), "%")
