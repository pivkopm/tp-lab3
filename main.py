"""Анализ расходов. Вариант 18."""
import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from analysis import Expenses, MovingAverage
from chart import BLUE, ORANGE, Chart
from source import CsvSource

BG = "#edf3f7"
INK = "#18364b"


def number(value):
    return f"{value:,.3f}".replace(",", " ").replace(".", ",")


def percent(value):
    return f"{value:+.2f} %".replace(".", ",")


def label(parent, text, size=16, color=INK, bold=False):
    style = "bold" if bold else "normal"
    return tk.Label(parent, text=text, anchor="w", fg=color,
                    bg=parent["bg"], font=("Segoe UI", -size,
                                            style))


class Window(tk.Tk):
    def __init__(self, source, method):
        super().__init__()
        self.source = source
        self.method = method
        self.series = None
        self.title("Потребительские расходы")
        self.configure(bg=BG, padx=20, pady=14)
        self.minsize(940, 630)
        self.geometry("1060x700")
        self.n = tk.StringVar(value="3")
        self.years = tk.StringVar(value="3")
        self.mode = tk.StringVar(value="Расходы")
        self.build()
        self.load(Path(__file__).with_name("expenses.csv"))
        self.bind("<Return>", self.calculate)

    def build(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x")
        label(top, "Потребительские расходы", 26, INK,
              True).pack(side="left")
        tk.Button(top, text="Открыть CSV", command=self.open,
                  relief="flat", bg="white", fg=BLUE,
                  padx=16, pady=6,
                  font=("Segoe UI", -16, "bold")).pack(
                      side="right")
        bar = tk.Frame(self, bg="white", padx=12, pady=10)
        bar.pack(fill="x", pady=12)
        for name, var, limit in [
                ("Окно n, лет", self.n, 15),
                ("Прогноз N, лет", self.years, 100)]:
            label(bar, name).pack(side="left")
            ttk.Spinbox(bar, from_=1, to=limit, width=5,
                        textvariable=var,
                        font=("Segoe UI", -16)).pack(
                            side="left", padx=(8, 24))
        tk.Button(bar, text="Рассчитать", bg=BLUE, fg="white",
                  font=("Segoe UI", -16, "bold"), padx=16,
                  relief="flat", command=self.calculate).pack(
                      side="left")
        self.file = label(bar, "", 15)
        self.file.pack(side="right")
        self.status = label(self, "", 15)
        self.status.pack(side="bottom", fill="x", pady=(8, 0))
        left = tk.Frame(self, bg="white", padx=8, pady=8)
        left.pack(side="left", fill="y")
        right = tk.Frame(self, bg="white", padx=14, pady=10)
        right.pack(side="right", fill="both", expand=True,
                   padx=(12, 0))
        self.table_view(left)
        self.chart_view(right)

    def table_view(self, box):
        names = ("Год", "Млрд долл.", "Изм., %")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=24,
                        font=("Segoe UI", -15))
        style.configure("Treeview.Heading",
                        font=("Segoe UI", -15, "bold"))
        self.table = ttk.Treeview(box, columns=names,
                                  show="headings", height=15)
        for name, width in zip(names, (74, 137, 95)):
            self.table.heading(name, text=name)
            self.table.column(name, width=width, anchor="e")
        self.table.tag_configure("even", background="#f0f6fa")
        self.table.tag_configure("next", foreground=ORANGE,
                                 background="#fff2e7")
        scroll = ttk.Scrollbar(box, command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.config(yscrollcommand=scroll.set)
        self.table.pack(fill="both", expand=True)

    def chart_view(self, box):
        row = tk.Frame(box, bg="white")
        row.pack(fill="x")
        self.unit = label(row, "", 17, INK, True)
        self.unit.pack(side="left")
        select = ttk.Combobox(
            row, textvariable=self.mode, state="readonly",
            values=("Расходы", "Изменение за год"), width=19,
            font=("Segoe UI", -15))
        select.pack(side="right")
        select.bind("<<ComboboxSelected>>", self.plot)
        self.chart = Chart(box)
        self.chart.pack(fill="both", expand=True)
        self.key = label(box, "", 15, ORANGE, True)
        self.key.pack(anchor="w")
        self.stats = label(box, "", 16, BLUE, True)
        self.stats.pack(anchor="w", pady=5)
        self.result = label(box, "", 17, INK, True)
        self.result.pack(anchor="w")

    def open(self):
        path = filedialog.askopenfilename(
            title="Выберите данные за 15 лет",
            filetypes=[("Данные CSV", "*.csv")])
        if path:
            self.load(Path(path))

    def load(self, path):
        try:
            rows = self.source.read(path)
            self.update_data(Expenses(rows), path.name)
        except (OSError, ValueError, csv.Error) as err:
            self.error(err)

    def calculate(self, event=None):
        if self.series:
            try:
                self.update_data(self.series, self.filename)
            except ValueError as err:
                self.error(err)

    def error(self, err):
        note = " Сохранён прошлый расчёт." if self.series else ""
        self.status.config(text=str(err) + note, fg="#ab2c23")

    def update_data(self, series, name):
        try:
            n, years = int(self.n.get()), int(self.years.get())
        except ValueError:
            raise ValueError("Введите целые числа для n и N.")
        future = series.future(self.method, n, years)
        # Меняем экран лишь после успешной проверки данных.
        self.series = series
        self.filename = name
        self.future = future
        self.file.config(text=name[:26])
        self.table.delete(*self.table.get_children())
        for i, (year, cost) in enumerate(series.rows):
            rate = percent(series.rates[year]) if i else "–"
            tag = "even" if i % 2 == 0 else "odd"
            self.table.insert("", "end", tags=(tag,),
                              values=(year, number(cost), rate))
        for year, cost in future:
            self.table.insert("", "end", tags=("next",),
                              values=(year, number(cost), "прогноз"))
        (lo, a), (hi, b) = series.extremes()
        self.stats.config(text=(
            f"Минимум   {percent(lo)} ({a})       "
            f"Максимум   {percent(hi)} ({b})"))
        first, value = future[0]
        self.result.config(text=(
            f"Прогноз на {first} год   {number(value)} млрд долл."))
        self.status.config(fg=INK, text=(
            f"Факт за {first-15}–{first-1} гг.    /    "
            f"Окно {n}    /    Прогноз до {future[-1][0]} г."))
        self.plot()

    def plot(self, event=None):
        if not self.series:
            return
        if self.mode.get() == "Расходы":
            self.unit.config(text="Расходы, млрд долл.")
            self.key.config(text="Пунктир и строки внизу – прогноз")
            self.chart.show(self.series.rows, self.future)
        else:
            self.unit.config(text="Изменение к прошлому году, %")
            self.key.config(text="На графике только фактические данные")
            self.chart.show(list(self.series.rates.items()))


if __name__ == "__main__":
    Window(CsvSource(), MovingAverage()).mainloop()
