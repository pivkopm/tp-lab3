"""Ввод годовых расходов из CSV."""
import csv
from math import isfinite


class CsvSource:
    def read(self, path):
        rows = []
        with open(path, encoding="utf-8-sig", newline="") as f:
            data = csv.reader(f, delimiter=";", strict=True)
            if next(data, None) != ["year", "expenses"]:
                raise ValueError("Нужен заголовок year;expenses")
            for line, row in enumerate(data, 2):
                if not row:
                    continue
                try:
                    year, value = row
                    year = int(year)
                    cost = float(value.replace(",", "."))
                except ValueError:
                    raise ValueError(
                        f"Строка {line}. Проверьте год и сумму.")
                if not 1000 <= year <= 9999:
                    raise ValueError(f"Год вне диапазона. Строка {line}")
                if not isfinite(cost) or cost <= 0:
                    raise ValueError(
                        f"Строка {line}. Нужна сумма больше нуля.")
                rows.append((year, cost))
        if len(rows) != 15:
            raise ValueError("Требуется ровно 15 годовых значений.")
        rows.sort()
        years = [y for y, _ in rows]
        if years != list(range(years[0], years[0] + 15)):
            raise ValueError("В годах есть пропуск или повтор.")
        return rows
