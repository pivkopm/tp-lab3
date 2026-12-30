"""Статистика ряда и прогноз."""
from abc import ABC, abstractmethod
from statistics import fmean


class Forecast(ABC):
    @abstractmethod
    def predict(self, values, n, years):
        """Вернуть прогноз на заданное количество лет."""


class MovingAverage(Forecast):
    def predict(self, values, n, years):
        if not 1 <= n <= len(values):
            raise ValueError("Окно должно быть от 1 до 15 лет.")
        if not 1 <= years <= 100:
            raise ValueError("Прогноз доступен на 1–100 лет.")
        history = list(values)
        for _ in range(years):
            # Каждый прогноз участвует в следующем расчёте.
            history.append(fmean(history[-n:]))
        return history[-years:]


class Expenses:
    def __init__(self, rows):
        self.rows = tuple(rows)
        self.rates = {}
        for (_, last), (year, now) in zip(rows, rows[1:]):
            self.rates[year] = (now - last) / last * 100

    def extremes(self):
        # Ищем минимум и максимум только среди фактов.
        pairs = [(r, y) for y, r in self.rates.items()]
        return min(pairs), max(pairs)

    def future(self, method: Forecast, n, years):
        values = [cost for _, cost in self.rows]
        prediction = method.predict(values, n, years)
        first = self.rows[-1][0] + 1
        return list(enumerate(prediction, start=first))
