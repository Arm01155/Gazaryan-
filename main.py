import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class CurrencyConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        # Фиксированные курсы валют (относительно USD)
        self.exchange_rates = {
            "USD": 1.0,
            "EUR": 0.92,
            "RUB": 91.50,
            "GBP": 0.79,
            "JPY": 151.20,
            "CNY": 7.24,
            "CAD": 1.37,
            "CHF": 0.91,
            "AUD": 1.53,
            "TRY": 32.15
        }
        
        # Доступные валюты
        self.currencies = list(self.exchange_rates.keys())

        # Переменные
        self.from_currency = tk.StringVar(value="USD")
        self.to_currency = tk.StringVar(value="EUR")
        self.amount = tk.StringVar()
        self.result = tk.StringVar()

        # История
        self.history_file = "history.json"
        self.history = self.load_history()

        # Создание интерфейса
        self.create_widgets()
        self.update_history_table()

    def get_exchange_rate(self, from_curr, to_curr):
        """Получение курса обмена из фиксированных данных"""
        if from_curr in self.exchange_rates and to_curr in self.exchange_rates:
            # Конвертация через USD как базовую валюту
            rate_from_usd = self.exchange_rates[from_curr]
            rate_to_usd = self.exchange_rates[to_curr]
            return rate_to_usd / rate_from_usd
        return None

    def convert(self):
        """Конвертация валюты"""
        # Проверка корректности ввода
        try:
            amount_value = float(self.amount.get())
            if amount_value <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом.")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число.")
            return

        from_curr = self.from_currency.get()
        to_curr = self.to_currency.get()
        rate = self.get_exchange_rate(from_curr, to_curr)

        if rate is None:
            messagebox.showerror("Ошибка", "Ошибка получения курса обмена.")
            return

        converted_amount = amount_value * rate
        self.result.set(f"{converted_amount:.2f} {to_curr}")

        # Сохранение в историю
        history_entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "from": from_curr,
            "to": to_curr,
            "amount": amount_value,
            "rate": round(rate, 4),
            "result": round(converted_amount, 2)
        }
        self.history.append(history_entry)
        self.save_history()
        self.update_history_table()

    def load_history(self):
        """Загрузка истории из JSON"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_history(self):
        """Сохранение истории в JSON"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def update_history_table(self):
        """Обновление таблицы истории"""
        # Очистка таблицы
        for row in self.history_table.get_children():
            self.history_table.delete(row)

        # Добавление записей
        for entry in reversed(self.history[-10:]):  # Показываем последние 10 операций
            self.history_table.insert("", "end", values=(
                entry["date"],
                entry["from"],
                entry["to"],
                entry["amount"],
                f"{entry['rate']:.4f}",
                f"{entry['result']:.2f}"
            ))

    def clear_history(self):
        """Очистка истории"""
        if messagebox.askyesno("Подтверждение", "Очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_history_table()

    def show_all_history(self):
        """Показать всю историю в отдельном окне"""
        if not self.history:
            messagebox.showinfo("История", "История пуста")
            return
            
        history_window = tk.Toplevel(self.root)
        history_window.title("Полная история конвертаций")
        history_window.geometry("800x500")
        
        # Таблица для полной истории
        columns = ("Дата", "Из", "В", "Сумма", "Курс", "Результат")
        tree = ttk.Treeview(history_window, columns=columns, show="headings", height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(history_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Добавление всех записей
        for entry in reversed(self.history):
            tree.insert("", "end", values=(
                entry["date"],
                entry["from"],
                entry["to"],
                entry["amount"],
                f"{entry['rate']:.4f}",
                f"{entry['result']:.2f}"
            ))

    def create_widgets(self):
        """Создание элементов интерфейса"""
        # Фрейм конвертации
        frame_convert = ttk.LabelFrame(self.root, text="Конвертация", padding=10)
        frame_convert.pack(fill="x", padx=10, pady=5)

        # Из валюты
        ttk.Label(frame_convert, text="Из:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        from_menu = ttk.Combobox(frame_convert, textvariable=self.from_currency, 
                                 values=self.currencies, width=10, state="readonly")
        from_menu.grid(row=0, column=1, padx=5, pady=5)

        # В валюту
        ttk.Label(frame_convert, text="В:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        to_menu = ttk.Combobox(frame_convert, textvariable=self.to_currency, 
                               values=self.currencies, width=10, state="readonly")
        to_menu.grid(row=0, column=3, padx=5, pady=5)

        # Сумма
        ttk.Label(frame_convert, text="Сумма:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(frame_convert, textvariable=self.amount, width=15).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(frame_convert, text="Конвертировать", command=self.convert).grid(row=1, column=2, columnspan=2, pady=5)

        # Результат
        ttk.Label(frame_convert, text="Результат:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        result_entry = ttk.Entry(frame_convert, textvariable=self.result, state="readonly", width=20)
        result_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5)

        # Информация о курсах
        info_frame = ttk.LabelFrame(self.root, text="Текущие курсы (относительно USD)", padding=10)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        # Отображение курсов валют
        rates_text = ""
        for i, (currency, rate) in enumerate(self.exchange_rates.items()):
            rates_text += f"{currency}: {rate}  "
            if (i + 1) % 4 == 0:
                rates_text += "\n"
        
        ttk.Label(info_frame, text=rates_text, justify="left").pack()

        # Фрейм истории
        frame_history = ttk.LabelFrame(self.root, text="История конвертаций (последние 10)", padding=10)
        frame_history.pack(fill="both", expand=True, padx=10, pady=5)

        # Таблица истории
        columns = ("Дата", "Из", "В", "Сумма", "Курс", "Результат")
        self.history_table = ttk.Treeview(frame_history, columns=columns, show="headings", height=10)

        for col in columns:
            self.history_table.heading(col, text=col)
            if col == "Дата":
                self.history_table.column(col, width=130)
            elif col == "Сумма" or col == "Результат":
                self.history_table.column(col, width=100)
            else:
                self.history_table.column(col, width=80)

        scrollbar = ttk.Scrollbar(frame_history, orient="vertical", command=self.history_table.yview)
        self.history_table.configure(yscrollcommand=scrollbar.set)

        self.history_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопки управления историей
        button_frame = ttk.Frame(frame_history)
        button_frame.pack(fill="x", pady=5)
        
        ttk.Button(button_frame, text="Очистить историю", command=self.clear_history).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Показать всю историю", command=self.show_all_history).pack(side="left", padx=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverter(root)
    root.mainloop()