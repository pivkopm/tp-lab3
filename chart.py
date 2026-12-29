"""График расходов и годового изменения."""
import tkinter as tk

BLUE = "#116795"
ORANGE = "#bb501d"
TEXT = "#405970"


class Chart(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, bg="white", width=460,
                         height=265, highlightthickness=0)
        self.data = []
        self.bind("<Configure>", self.draw)

    def show(self, past, future=()):
        self.data = list(past) + list(future)
        self.split = len(past)
        self.draw()

    def draw(self, event=None):
        self.delete("all")
        if not self.data or self.winfo_width() < 150:
            return
        width = self.winfo_width() - 112
        height = self.winfo_height() - 68
        years, values = zip(*self.data)
        low, high = min(values), max(values)
        span = high - low or max(abs(high), 1)
        low -= span * 0.1
        high += span * 0.1

        def x(i):
            return 82 + i * width / (len(years) - 1)

        def y(v):
            return 20 + height * (high - v) / (high - low)

        def label(a, b, text, anchor="center"):
            self.create_text(a, b, text=text, fill=TEXT,
                             anchor=anchor,
                             font=("Segoe UI", -13))

        for k in range(6):
            v = low + (high - low) * k / 5
            self.create_line(82, y(v), x(len(years)-1),
                             y(v), fill="#e1e9ef")
            value = f"{v:,.1f}".replace(",", " ")
            label(73, y(v), value.replace(".", ","), "e")
        if low < 0 < high:
            self.create_line(82, y(0), x(len(years)-1),
                             y(0), fill=TEXT, dash=(3, 4))
        end = len(years) - 1
        step = max(1, round(58 * end / width))
        for i in range(0, end, step):
            if x(end) - x(i) > 44:
                label(x(i), height + 42, years[i])
        label(x(end), height + 42, years[end])

        for i, v in enumerate(values):
            color = BLUE if i < self.split else ORANGE
            if i:
                # Прогноз начинается в последней точке факта.
                self.create_line(
                    x(i-1), y(values[i-1]), x(i), y(v),
                    width=3, fill=color,
                    dash=(6, 3) if i >= self.split else ())
            r = 4 if end < 40 else 2
            self.create_oval(x(i)-r, y(v)-r, x(i)+r, y(v)+r,
                             fill=color, outline="white")
