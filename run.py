import tkinter as tk
from frontend.auth_screen import LoginFrame
from frontend.main_window import MainWindow
from backend.database import init_db
import threading
import time


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LanGame Администратор")
        self.geometry("1300x800")

        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.show_login()

    def show_login(self):
        for w in self.container.winfo_children(): w.destroy()
        f = LoginFrame(self.container, on_login_success=self.show_main)
        f.pack(fill="both", expand=True)

    def show_main(self, username):
        for w in self.container.winfo_children(): w.destroy()
        m = MainWindow(self.container, username, on_logout=self.show_login)
        m.pack(fill="both", expand=True)


def start_backend():
    from backend.server import app
    init_db()
    app.run(port=5000, debug=False, use_reloader=False)


if __name__ == "__main__":
    # Запускаем Flask бэкенд в фоновом отдельном потоке
    server_thread = threading.Thread(target=start_backend, daemon=True)
    server_thread.start()

    # Даем серверу полсекунды на запуск и открываем окно Tkinter
    time.sleep(0.5)

    app = Launcher()
    app.mainloop()
