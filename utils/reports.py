import requests
from tkinter import messagebox

def export_low_rating():
    url = "http://127.0.0.1:5000/api/report/risk_zone"
    download_report(url, "Отчет_Зона_Риска.xlsx")

def export_violations():
    # Эта функция отсутствовала, поэтому кнопка вызывала ошибку
    url = "http://127.0.0.1:5000/api/report/violations"
    download_report(url, "Отчет_Нарушения.xlsx")

def download_report(url, filename):
    try:
        response = requests.get(url)
        if response.status_code == 200:
            with open(filename, "wb") as f:
                f.write(response.content)
            messagebox.showinfo("Успех", f"Отчет {filename} сохранен!")
        else:
            messagebox.showerror("Ошибка", f"Сервер ответил кодом {response.status_code}")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось скачать: {e}")
