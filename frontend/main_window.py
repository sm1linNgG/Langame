import tkinter as tk
from frontend.pc_grid_view import PCGridView
from frontend.guest_profile_view import GuestProfileView
from frontend.blocked_list_view import BlockedListView
import utils.reports as reports


class MainWindow(tk.Frame):
    def __init__(self, parent, username, on_logout):
        super().__init__(parent, bg="#e6e6e6")
        self.username = username
        self.on_logout = on_logout

        # 1. Верхняя тонкая вкладка ("Администрирование | Управление ПК") как на скринах
        top_tab_bar = tk.Frame(self, bg="#ffffff", height=25)
        top_tab_bar.pack(fill="x", side="top")
        top_tab_bar.pack_propagate(False)

        tk.Label(top_tab_bar, text="Администрирование", font=("Arial", 9), fg="grey", bg="#ffffff", padx=10).pack(
            side="left")
        tk.Label(top_tab_bar, text="Управление ПК", font=("Arial", 9, "bold"), fg="black", bg="#e6e6e6", padx=10).pack(
            side="left")

        # Главный контейнер под верхней вкладкой
        content_layout = tk.Frame(self, bg="#e6e6e6")
        content_layout.pack(fill="both", expand=True)
        sidebar = tk.Frame(content_layout, bg="#1a1a1a", width=240)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Блок Логотипа LANGAME
        logo_frame = tk.Frame(sidebar, bg="#1a1a1a")
        logo_frame.pack(fill="x", pady=(15, 5), padx=15)
        tk.Label(logo_frame, text="L", font=("Arial", 20, "bold"), fg="#e50914", bg="#1a1a1a").pack(side="left")
        tk.Label(logo_frame, text="ANGAME", font=("Arial", 16, "bold"), fg="white", bg="#1a1a1a").pack(side="left",
                                                                                                       pady=3)

        # Кнопка "Тест" под логотипом
        tk.Button(sidebar, text="Тест", font=("Arial", 10), fg="white", bg="#333333", bd=0, height=1, width=22).pack(
            pady=(5, 15))

        # Список всех разделов
        menu_items = [
            ("📊  Статистика", self.stub_action),
            ("📄  Отчеты", self.open_reports),
            ("🍔  Товары", self.stub_action),
            ("🛒  Заказы", self.stub_action),
            ("📅  Бронирование", self.stub_action),
            ("🔑  Аккаунты лаунчеров", self.stub_action),
            ("🎮  Аккаунты игр", self.stub_action),
            ("🖥  Управление ПК", self.open_pc),
            ("🔔  История уведомлений", self.stub_action),
            ("🛎  Заказы гостей", self.stub_action),
            ("⚠️  Проблемы гостей", self.stub_action),
            ("💬  Чаты", self.stub_action),
            ("🚫  Черный список (ТЗ)", self.open_blocked)  # Наш кастомный раздел под ТЗ
        ]

        self.menu_buttons = {}
        for text, command in menu_items:
            if "Управление ПК" in text:
                btn = tk.Button(sidebar, text=text, font=("Arial", 10, "bold"), fg="white", bg="#cc182b", bd=0,
                                anchor="w", padx=20, height=2, command=command)
            elif "ТЗ" in text:
                btn = tk.Button(sidebar, text=text, font=("Arial", 10, "bold"), fg="#28a745", bg="#1a1a1a", bd=0,
                                anchor="w", padx=20, height=2, command=command)
            else:
                btn = tk.Button(sidebar, text=text, font=("Arial", 10), fg="#9c9c9c", bg="#1a1a1a", bd=0, anchor="w",
                                padx=20, height=2, command=command)

            btn.pack(fill="x")
            self.menu_buttons[text] = btn

        # 3. Правая рабочая область
        right_area = tk.Frame(content_layout, bg="#e6e6e6")
        right_area.pack(side="right", fill="both", expand=True)

        # Красная шапка "Управление РС"
        top_bar = tk.Frame(right_area, bg="#cc182b", height=50)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        tk.Label(top_bar, text="Управление РС", font=("Arial", 12, "bold"), fg="white", bg="#cc182b").pack(side="left",
                                                                                                           padx=20,
                                                                                                           pady=12)
        tk.Button(top_bar, text="Выйти", bg="#1a1a1a", fg="white", font=("Arial", 9), bd=0, padx=15, pady=5,
                  command=on_logout).pack(side="right", padx=20, pady=10)
        tk.Button(top_bar, text="Создать тикет", bg="white", fg="#cc182b", font=("Arial", 9, "bold"), bd=0, padx=15,
                  pady=5).pack(side="right", pady=10)

        # Контентная зона для динамических экранов
        self.work_area = tk.Frame(right_area, bg="#e6e6e6")
        self.work_area.pack(fill="both", expand=True, padx=20, pady=20)

        # Инициализируем первый экран
        self.open_pc()

    def update_sidebar_selection(self, active_text):
        """Красиво подсвечивает выбранный пункт меню, убирая выделение с остальных"""
        for text, btn in self.menu_buttons.items():
            if text == active_text:
                btn.config(bg="#cc182b", fg="white", font=("Arial", 10, "bold"))
            elif "ТЗ" in text:
                btn.config(bg="#1a1a1a", fg="#28a745", font=("Arial", 10, "bold"))
            else:
                btn.config(bg="#1a1a1a", fg="#9c9c9c", font=("Arial", 10))

    def stub_action(self):
        from tkinter import messagebox
        messagebox.showinfo("Инфо", "Этот раздел имитирован под оригинальный интерфейс Langame.")

    def open_pc(self):
        self.update_sidebar_selection("🖥  Управление ПК")
        for w in self.work_area.winfo_children(): w.destroy()
        PCGridView(self.work_area, self.open_guests).pack(fill="both", expand=True)

    def open_guests(self):
        # Оставляем подсветку на ПК, так как "Гости" вызываются изнутри сетки компьютеров
        for w in self.work_area.winfo_children(): w.destroy()
        GuestProfileView(self.work_area, self.username, self.open_pc).pack(fill="both", expand=True)

    def open_blocked(self):
        self.update_sidebar_selection("🚫  Черный список (ТЗ)")
        for w in self.work_area.winfo_children(): w.destroy()
        BlockedListView(self.work_area).pack(fill="both", expand=True)

    def open_reports(self):
        self.update_sidebar_selection("📄  Отчеты")
        for w in self.work_area.winfo_children(): w.destroy()

        tk.Label(self.work_area, text="Генерация Excel-отчетов", font=("Arial", 14, "bold"), bg="#e6e6e6").pack(
            anchor="w", pady=10)
        box = tk.Frame(self.work_area, bg="white", padx=20, pady=20)
        box.pack(fill="x")

        # В main_window.py, блок open_reports:
        tk.Button(box, text="📥 Выгрузить в Excel: Зона риска (<= 70)",
                  bg="#28a745", fg="white", bd=0, padx=15, pady=10,
                  command=reports.export_low_rating).pack(fill="x", pady=5)
        tk.Button(box, text="📥 Выгрузить в Excel: Журнал частых нарушений", bg="#28a745", fg="white", bd=0, padx=15,
                  pady=10, command=reports.export_violations).pack(fill="x", pady=5)