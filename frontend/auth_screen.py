import tkinter as tk
from tkinter import messagebox
import requests


class LoginFrame(tk.Frame):
    def __init__(self, parent, on_login_success):
        super().__init__(parent, bg="#1a1a1a")
        self.on_login_success = on_login_success

        box = tk.Frame(self, bg="#ffffff", padx=30, pady=30, bd=1, relief="solid")
        box.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(box, text="LanGame", font=("Arial", 18, "bold"), fg="#e50914", bg="white").pack(pady=(0, 5))
        tk.Label(box, text="Вход в систему", font=("Arial", 11), fg="grey", bg="white").pack(pady=(0, 20))

        tk.Label(box, text="ЛОГИН", font=("Arial", 8, "bold"), fg="#333", bg="white").pack(anchor="w")
        self.ent_user = tk.Entry(box, font=("Arial", 11), width=25, bd=1, relief="solid")
        self.ent_user.pack(pady=(2, 12), ipady=3)
        self.ent_user.insert(0, "admin")

        tk.Label(box, text="ПАРОЛЬ", font=("Arial", 8, "bold"), fg="#333", bg="white").pack(anchor="w")
        self.ent_pass = tk.Entry(box, font=("Arial", 11), width=25, show="*", bd=1, relief="solid")
        self.ent_pass.pack(pady=(2, 20), ipady=3)
        self.ent_pass.insert(0, "admin123")

        tk.Button(box, text="Войти в консоль", font=("Arial", 10, "bold"), bg="#cc182b", fg="white", bd=0, width=22,
                  height=2, command=self.attempt_login).pack()

    def attempt_login(self):
        u, p = self.ent_user.get(), self.ent_pass.get()
        try:
            res = requests.post("http://127.0.0.1:5000/api/login", json={"username": u, "password": p}).json()
            if res.get("success"):
                self.on_login_success(u)
            else:
                messagebox.showerror("Ошибка", "Неверный логин или пароль!")
        except:
            messagebox.showerror("Ошибка", "Запустите сервер (server.py)!")