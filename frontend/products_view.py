import tkinter as tk
from tkinter import messagebox
import requests


class ProductsView(tk.Frame):
    def __init__(self, parent, admin_name, get_active_client_fn, back_callback):
        super().__init__(parent, bg="#e6e6e6")
        self.admin_name = admin_name
        # Функция, которая будет спрашивать у вкладки Гости ID текущего выбранного человека
        self.get_active_client_fn = get_active_client_fn
        self.current_category = "Товары"

        # Верхняя панель навигации
        top_frame = tk.Frame(self, bg="#e6e6e6")
        top_frame.pack(fill="x", pady=(0, 15))

        tk.Button(top_frame, text="← Назад", font=("Arial", 9, "bold"), bg="#333333", fg="white", bd=0, padx=12, pady=6,
                  command=back_callback).pack(side="left")

        # Заголовок по центру в стиле Langame
        tk.Label(self, text="Товары и услуги", font=("Arial", 16, "bold"), bg="#e6e6e6", fg="#1a1a1a").pack(pady=5)
        tabs_frame = tk.Frame(self, bg="#e6e6e6")
        tabs_frame.pack(pady=10)

        self.btn_cat_goods = tk.Button(tabs_frame, text="Товары", font=("Arial", 10, "bold"), bg="#cc182b", fg="white",
                                       bd=0, width=15, pady=6, command=lambda: self.switch_category("Товары"))
        self.btn_cat_goods.pack(side="left", padx=5)

        self.btn_cat_services = tk.Button(tabs_frame, text="Услуги", font=("Arial", 10, "bold"), bg="#4a4a4a",
                                          fg="white", bd=0, width=15, pady=6,
                                          command=lambda: self.switch_category("Услуги"))
        self.btn_cat_services.pack(side="left", padx=5)

        # --- ПОЛЕ ПОИСКА ---
        search_frame = tk.Frame(self, bg="#e6e6e6")
        search_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(search_frame, text="🔍", font=("Arial", 11), bg="#e6e6e6").pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 11), bg="white")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.search_entry.bind("<KeyRelease>", lambda event: self.load_products())

        # --- СПИСОК ТОВАРОВ (ТАБЛИЧНЫЙ ВИД) ---
        self.list_container = tk.Frame(self, bg="white", bd=1, relief="solid")
        self.list_container.pack(fill="both", expand=True, padx=20, pady=10)
        self.load_products()

    def switch_category(self, category):
        self.current_category = category
        if category == "Товары":
            self.btn_cat_goods.config(bg="#cc182b")
            self.btn_cat_services.config(bg="#4a4a4a")
        else:
            self.btn_cat_goods.config(bg="#4a4a4a")
            self.btn_cat_services.config(bg="#cc182b")
        self.load_products()

    def load_products(self):
        # Очищаем старый список перед отрисовкой нового
        for widget in self.list_container.winfo_children():
            widget.destroy()

        # Отрендерим шапку таблицы
        header = tk.Frame(self.list_container, bg="#f1f1f1", pady=5)
        header.pack(fill="x")
        tk.Label(header, text="НАИМЕНОВАНИЕ", font=("Arial", 9, "bold"), bg="#f1f1f1", anchor="w").pack(side="left",
                                                                                                        padx=15,
                                                                                                        fill="x",
                                                                                                        expand=True)
        tk.Label(header, text="ЦЕНА", font=("Arial", 9, "bold"), bg="#f1f1f1", width=12).pack(side="left")
        tk.Label(header, text="КОЛИЧЕСТВО", font=("Arial", 9, "bold"), bg="#f1f1f1", width=15).pack(side="left")
        tk.Label(header, text="ДЕЙСТВИЕ", font=("Arial", 9, "bold"), bg="#f1f1f1", width=15).pack(side="left", padx=10)

        search_txt = self.search_entry.get().strip()

        try:
            url = f"http://127.0.0.1:5000/api/products?category={self.current_category}&search={search_txt}"
            products = requests.get(url).json()

            for p in products:
                row = tk.Frame(self.list_container, bg="white", pady=6, bd=0)
                row.pack(fill="x", side="top")

                # Разделительная полоса снизу
                sep = tk.Frame(self.list_container, height=1, bg="#e0e0e0")
                sep.pack(fill="x")

                # Имя товара
                tk.Label(row, text=p["name"], font=("Arial", 10), bg="white", fg="#333333", anchor="w", wraplength=400,
                         justify="left").pack(side="left", padx=15, fill="x", expand=True)

                # Цена
                tk.Label(row, text=f"{p['price']:.0f}", font=("Arial", 10, "bold"), bg="white", fg="#1a1a1a",
                         width=12).pack(side="left")

                # Поле ввода количества
                qty_entry = tk.Entry(row, font=("Arial", 10), width=6, justify="center", bd=1, relief="solid")
                qty_entry.pack(side="left", padx=35)
                qty_entry.insert(0, "1")

                # Кнопка добавить (купить)
                buy_btn = tk.Button(
                    row, text="Добавить", font=("Arial", 9, "bold"),
                    bg="#cc182b", fg="white", bd=0, width=12, pady=4,
                    command=lambda prod_id=p["id"], ent=qty_entry: self.execute_purchase(prod_id, ent)
                )
                buy_btn.pack(side="left", padx=10)

        except Exception as e:
            tk.Label(self.list_container, text=f"Ошибка загрузки данных: {e}", bg="white", fg="red").pack(pady=20)

    def execute_purchase(self, product_id, qty_entry):
        # Вытягиваем ID гостя, который сейчас открыт на вкладке Гостей
        active_client_id = self.get_active_client_fn()

        if not active_client_id:
            messagebox.showwarning("Внимание",
                                   "Сначала выберите гостя во вкладке 'Гости', чтобы провести списание средств!")
            return

        try:
            quantity = int(qty_entry.get().strip())
            if quantity <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число товаров!")
            return

        try:
            res = requests.post("http://127.0.0.1:5000/api/buy", json={
                "client_id": active_client_id,
                "product_id": product_id,
                "quantity": quantity,
                "admin": self.admin_name
            }).json()

            if res.get("success"):
                messagebox.showinfo("Успех", "Товар успешно добавлен! Сумма списана с баланса гостя.")
                qty_entry.delete(0, tk.END)
                qty_entry.insert(0, "1")
            else:
                messagebox.showerror("Ошибка продажи", res.get("error", "Неизвестная ошибка"))
        except Exception as e:
            messagebox.showerror("Ошибка сети", f"Нет связи с сервером продаж: {e}")