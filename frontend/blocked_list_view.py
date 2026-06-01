import tkinter as tk
import requests

class BlockedListView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#e6e6e6")
        tk.Label(self, text="Список заблокированных клиентов (Рейтинг <= 50)", font=("Arial", 14, "bold"), fg="#dc3545", bg="#e6e6e6").pack(anchor="w")
        self.box = tk.Frame(self, bg="white", padx=15, pady=15)
        self.box.pack(fill="both", expand=True, pady=10)
        self.refresh()

    def refresh(self):
        for w in self.box.winfo_children(): w.destroy()
        try:
            res = requests.get("http://127.0.0.1:5000/api/blocked").json()
            for name, phone, rating in res["blocked"]:
                tk.Label(self.box, text=f"🤬 {name} ({phone}) — Рейтинг: {rating} Pts (БАН)", font=("Arial", 10, "bold"), fg="red", bg="white").pack(anchor="w", pady=3)
        except:
            tk.Label(self.box, text="Сервер отключен.", bg="white").pack()