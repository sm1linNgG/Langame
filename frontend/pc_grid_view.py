import tkinter as tk
from tkinter import messagebox


class PCGridView(tk.Frame):
    def __init__(self, parent, show_guests_callback):
        super().__init__(parent, bg="#e6e6e6")
        f_buttons_frame = tk.Frame(self, bg="#e6e6e6")
        f_buttons_frame.pack(fill="x", pady=(0, 15))
        f_menu_items = [
            ("🥣\nТовары и услуги\n(F1)", self.stub_action),
            ("👥\nГости\n(F2)", show_guests_callback),
            ("📈\nИной доход\n(F3)", self.stub_action),
            ("📉\nРасход\n(F4)", self.stub_action),
            ("💰\nИнкассация\n(F7)", self.stub_action),
            ("💳\nСертификаты\n(F8)", self.stub_action),
        ]

        for text, command in f_menu_items:
            card = tk.Frame(f_buttons_frame, bg="white", bd=0, highlightthickness=0)
            card.pack(side="left", padx=4, fill="both", expand=True)

            btn = tk.Button(
                card,
                text=text,
                font=("Arial", 9),
                fg="#1a1a1a",
                bg="white",
                activebackground="#f8f9fa",
                bd=0,
                relief="flat",
                justify="center",
                padx=5,
                pady=12,
                command=command
            )
            btn.pack(fill="both", expand=True)

        #СЕТКА КОМПЬЮТЕРОВ (КАРТА ЗАЛА)
        grid_frame = tk.Frame(self, bg="#e6e6e6")
        grid_frame.pack(fill="both", expand=True)

        pcs = [
            ("F123TEST", "Занят", "#cc182b"),
            ("9", "Занят", "#cc182b"),
            ("22NV", "Занят", "#cc182b"),
            ("test66", "Свободен", "#28a745"),
            ("test77", "Свободен", "#28a745"),
            ("test88", "Занят", "#cc182b")
        ]

        for idx, (name, status, color) in enumerate(pcs):
            card = tk.Frame(grid_frame, bg="white", highlightbackground=color, highlightthickness=2, width=140,
                            height=130)
            card.grid(row=idx // 3, column=idx % 3, padx=10, pady=10)
            card.pack_propagate(False)

            tk.Label(card, text=name, font=("Arial", 11, "bold"), bg="white").pack(pady=(15, 2))
            tk.Label(card, text=status, font=("Arial", 9, "bold"), bg="white", fg=color).pack(pady=2)
            tk.Button(card, text="Сброс", bg="#cc182b", fg="white", font=("Arial", 8, "bold"), bd=0, width=12,
                      pady=2).pack(pady=5)

    def stub_action(self):
        messagebox.showinfo("Инфо", "Раздел находится в разработке и имитирует интерфейс оригинального Langame.")