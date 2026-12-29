"""Окно анализа расходов. Вариант 18."""
import tkinter as tk
from tkinter import ttk


class Window(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Потребительские расходы")
        self.minsize(890, 530)
        self.configure(padx=22, pady=18, bg="#eff4f7")
        tk.Label(self, text="Потребительские расходы",
                 font=("Segoe UI", -25, "bold"),
                 bg="#eff4f7", fg="#19324a").pack(anchor="w")
        self.controls = ttk.Frame(self, padding=12)
        self.controls.pack(fill="x", pady=12)
        self.body = ttk.Frame(self)
        self.body.pack(fill="both", expand=True)
        self.status = tk.StringVar(value="Выберите файл CSV")
        ttk.Label(self, textvariable=self.status,
                  padding=8).pack(fill="x")
        self.build()

    def build(self):
        # Начальный макет интерфейса.
        for caption in ("Открыть CSV", "Рассчитать"):
            ttk.Button(self.controls, text=caption,
                       state="disabled").pack(side="left")
        table = ttk.Treeview(self.body, show="headings",
                             columns=("Год", "Расходы", "Δ, %"))
        for key in table["columns"]:
            table.heading(key, text=key)
            table.column(key, width=110, anchor="center")
        table.pack(side="left", fill="y")
        ttk.Label(self.body, text="График расходов",
                  anchor="center").pack(fill="both", expand=True)


if __name__ == "__main__":
    Window().mainloop()
