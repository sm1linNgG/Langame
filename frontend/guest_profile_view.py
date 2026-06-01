import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import requests

class GuestProfileView(tk.Frame):
    def __init__(self, parent, admin_name, back_callback):
        super().__init__(parent, bg="#e6e6e6")
        self.admin_name = admin_name
        self.active_client_id = None

        # Кнопка возврата назад
        tk.Button(self, text="← Назад к схеме зала", font=("Arial", 9, "bold"), bg="#333333", fg="white", bd=0, padx=12,
                  pady=6, command=back_callback).pack(anchor="w", pady=(0, 15))

        # Панель поиска
        search_frame = tk.Frame(self, bg="#e6e6e6")
        search_frame.pack(fill="x", pady=(0, 15))

        self.search_entry = tk.Entry(search_frame, font=("Arial", 12), bg="white", width=40)
        self.search_entry.pack(side="left", padx=(0, 10), ipady=4)
        self.search_entry.insert(0, "0001")
        tk.Button(search_frame, text="Поиск в БД", font=("Arial", 10, "bold"), bg="#cc182b", fg="white", bd=0, padx=15,
                  command=self.search_guest).pack(side="left", ipady=2)

        # Главный контейнер профиля
        self.profile_frame = tk.Frame(self, bg="white", bd=1, relief="solid", padx=20, pady=20)

        # Шапка профиля
        header_frame = tk.Frame(self.profile_frame, bg="white")
        header_frame.pack(fill="x", anchor="w")

        self.lbl_emoji = tk.Label(header_frame, text="😊", font=("Arial", 36), bg="white")
        self.lbl_emoji.pack(side="left", padx=(0, 15))

        info_text_frame = tk.Frame(header_frame, bg="white")
        info_text_frame.pack(side="left", fill="y")

        self.lbl_guest_name = tk.Label(info_text_frame, text="ФИО | Телефон", font=("Arial", 16, "bold"), bg="white")
        self.lbl_guest_name.pack(anchor="w")

        self.lbl_indicator = tk.Label(info_text_frame, text="Рейтинг", font=("Arial", 11, "bold"), fg="white",
                                      bg="grey", padx=12, pady=4)
        self.lbl_indicator.pack(anchor="w", pady=4)

        # Блок Финансов
        finance_frame = tk.LabelFrame(self.profile_frame, text=" Финансовое состояние гостя ",
                                      font=("Arial", 10, "bold"), bg="#fdfdfd", padx=15, pady=10)
        finance_frame.pack(fill="x", pady=10)

        self.lbl_balance = tk.Label(finance_frame, text="Баланс: 0.00 руб.", font=("Arial", 12, "bold"), fg="#1a1a1a",
                                    bg="#fdfdfd")
        self.lbl_balance.pack(side="left", padx=(10, 30))

        self.lbl_bonuses = tk.Label(finance_frame, text="Бонусы: 0 ★", font=("Arial", 12), fg="#666666", bg="#fdfdfd")
        self.lbl_bonuses.pack(side="left", padx=(0, 30))

        tk.Button(finance_frame, text="Пополнить баланс", bg="#cc182b", fg="white", font=("Arial", 10, "bold"), bd=0,
                  padx=15, pady=6, command=self.deposit_money).pack(side="right")

        # Панель управления
        ctrl_bar = tk.Frame(self.profile_frame, bg="white")
        ctrl_bar.pack(fill="x", pady=15)

        tk.Button(ctrl_bar, text="➕ Лояльность (+10)", bg="#28a745", fg="white", bd=0, padx=10, pady=5,
                  command=lambda: self.change_rating(10, "Лояльность")).pack(side="left", padx=3)
        tk.Button(ctrl_bar, text="➖ Штраф (-10)", bg="#ffc107", fg="black", bd=0, padx=10, pady=5,
                  command=lambda: self.change_rating(-10, "Списание")).pack(side="left", padx=3)

        self.cb_v_type = ttk.Combobox(ctrl_bar, values=[
            "1. Удар по девайсам (-15)", "2. Вейп в зале (-30)", "3. Мат и крики (-10)",
            "4. Торренты (-40)", "5. Побег без оплаты (-50)"
        ], state="readonly", width=25)
        self.cb_v_type.pack(side="left", padx=10)
        self.cb_v_type.current(0)

        tk.Button(ctrl_bar, text="Зафиксировать", bg="#dc3545", fg="white", bd=0, padx=12, pady=5,
                  command=self.apply_violation).pack(side="left", padx=3)

        self.btn_block_action = tk.Button(ctrl_bar, text="🚨 ЗАБЛОКИРОВАТЬ СРАЗУ", bg="#141414", fg="#dc3545",
                                          font=("Arial", 9, "bold"), bd=0, padx=12, pady=5)
        self.btn_block_action.pack(side="right", padx=10)

        # Примечания
        tk.Label(self.profile_frame, text="Служебные примечания:", bg="white", font=("Arial", 10)).pack(anchor="w", pady=(10, 2))
        self.note_entry = tk.Entry(self.profile_frame, font=("Arial", 11), width=60)
        self.note_entry.pack(anchor="w", pady=2, ipady=4)
        tk.Button(self.profile_frame, text="Добавить запись", bg="#1a1a1a", fg="white", bd=0, padx=15, pady=5,
                  command=self.add_note).pack(anchor="w", pady=5)

        self.txt_notes_history = tk.Text(self.profile_frame, height=6, bg="#f8f9fa", bd=1, relief="solid",
                                         font=("Courier", 10), padx=5, pady=5)
        self.txt_notes_history.pack(fill="x", pady=5)

    def search_guest(self):
        text = self.search_entry.get().strip()
        try:
            res = requests.get(f"http://127.0.0.1:5000/api/search?text={text}").json()
            if res.get("found"):
                self.active_client_id = res["id"]
                self.update_profile_ui(res)
                self.profile_frame.pack(fill="x", pady=10)
            else:
                messagebox.showinfo("Инфо", "Клиент не найден.")
                self.profile_frame.pack_forget()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка связи с сервером: {e}")

    def update_profile_ui(self, res):
        """Единый метод обновления интерфейса"""
        self.lbl_guest_name.config(text=f"{res['name']} | {res['phone']}")
        self.lbl_balance.config(text=f"Баланс: {res.get('balance', 0.0):,.2f} руб.")
        self.lbl_bonuses.config(text=f"Бонусы: {res.get('bonuses', 0)} ★")

        r = res["rating"]
        if r > 75: emoji, color, status = "😊", "#28a745", "ОТЛИЧНАЯ РЕПУТАЦИЯ"
        elif r > 50: emoji, color, status = "😐", "#ffc107", "ЗОНА РИСКА"
        else: emoji, color, status = "🤬", "#dc3545", "ЗАБЛОКИРОВАН"

        self.lbl_emoji.config(text=emoji, fg=color)
        self.lbl_indicator.config(text=f" Рейтинг: {r} Pts | {status} ", bg=color)

        if r <= 50:
            self.btn_block_action.config(text="🟢 РАЗБЛОКИРОВАТЬ / АМНИСТИЯ", bg="#28a745", fg="white", command=self.unblock_guest)
        else:
            self.btn_block_action.config(text="🚨 ЗАБЛОКИРОВАТЬ СРАЗУ", bg="#141414", fg="#dc3545", command=self.instant_block_guest)

        self.txt_notes_history.config(state="normal")
        self.txt_notes_history.delete("1.0", tk.END)
        self.txt_notes_history.insert("1.0", res["notes"])
        self.txt_notes_history.config(state="disabled")

    def deposit_money(self):
        if not self.active_client_id: return
        amount = simpledialog.askfloat("Пополнение", "Введите сумму:", minvalue=1.0, maxvalue=50000.0)
        if amount:
            res = requests.post("http://127.0.0.1:5000/api/deposit", json={"client_id": self.active_client_id, "amount": amount, "admin": self.admin_name}).json()
            if res.get("success"):
                messagebox.showinfo("Успех", "Баланс пополнен!")
                self.search_guest_by_id(self.active_client_id)

    def search_guest_by_id(self, client_id):
        res = requests.get(f"http://127.0.0.1:5000/api/search?text={client_id}").json()
        if res.get("found"): self.update_profile_ui(res)

    def change_rating(self, amount, reason):
        if not self.active_client_id: return
        requests.post("http://127.0.0.1:5000/api/modify_rating", json={"client_id": self.active_client_id, "amount": amount, "reason": reason, "admin": self.admin_name})
        self.search_guest_by_id(self.active_client_id)

    def apply_violation(self):
        if not self.active_client_id: return
        requests.post("http://127.0.0.1:5000/api/add_violation", json={"client_id": self.active_client_id, "type_id": self.cb_v_type.current() + 1})
        self.search_guest_by_id(self.active_client_id)

    def instant_block_guest(self):
        # Прямо здесь спрашиваем причину перед отправкой
        from tkinter import simpledialog
        reason = simpledialog.askstring("Причина блокировки", "Введите причину:")

        # Если нажали "Отмена", не делаем ничего
        if not reason:
            reason = "Без причины"

        # Теперь отправляем JSON, в котором гарантированно есть поле 'reason'
        payload = {
            "client_id": self.active_client_id,
            "reason": reason,
            "admin": self.admin_name
        }

        try:
            response = requests.post("http://127.0.0.1:5000/api/instant_block", json=payload)
            if response.status_code == 200:
                print("Блокировка прошла успешно!")
                self.search_guest_by_id(self.active_client_id)
            else:
                print(f"Ошибка сервера: {response.text}")
        except Exception as e:
            print(f"Ошибка соединения: {e}")

    def unblock_guest(self):
        if not self.active_client_id: return
        if messagebox.askyesno("🟢 Амнистия", "Разблокировать?"):
            requests.post("http://127.0.0.1:5000/api/unblock", json={"client_id": self.active_client_id, "admin": self.admin_name})
            self.search_guest_by_id(self.active_client_id)

    def add_note(self):
        if not self.active_client_id: return
        txt = self.note_entry.get().strip()
        if txt:
            requests.post("http://127.0.0.1:5000/api/add_note", json={"client_id": self.active_client_id, "text": txt})
            self.note_entry.delete(0, tk.END)
            self.search_guest_by_id(self.active_client_id)