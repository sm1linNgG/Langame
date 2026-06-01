import sqlite3
import pandas as pd
from backend.database import DB_NAME



def check_admin(username, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM administrators WHERE username=? AND password=?", (username, password))
    res = cursor.fetchone()
    if res:
        cursor.execute("INSERT INTO action_log (admin_username, action_text) VALUES (?, 'Успешный вход через API')",
                       (username,))
        conn.commit()
    conn.close()
    return res is not None


def search_client_by_db(text):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT c.id, c.phone, c.name, r.current_rating, r.is_blocked, c.status, c.balance, c.bonuses
        FROM clients c
        LEFT JOIN ratings r ON c.id = r.client_id
        WHERE c.id = ? OR c.phone = ?
    """, (text, text))

    res = cursor.fetchone()

    notes = ""
    if res:
        client_id = res[0]
        cursor.execute("SELECT note_text, created_at FROM notes WHERE client_id = ? ORDER BY created_at DESC",
                       (client_id,))
        notes_rows = cursor.fetchall()

        formatted_notes = []
        for row in notes_rows:
            note_text = row[0]
            created_at = row[1]
            # Обрезаем секунды у даты для красоты, если хочешь: [:16]
            formatted_notes.append(f"[{created_at[:16]}] {note_text}")

        notes = "\n".join(formatted_notes)

    conn.close()
    return res, notes


def db_modify_rating(client_id, amount, reason, admin):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT current_rating FROM ratings WHERE client_id=?", (client_id,))
    old_r = cursor.fetchone()[0]
    new_r = max(0, min(100, old_r + amount))
    cursor.execute("UPDATE ratings SET current_rating=? WHERE client_id=?", (new_r, client_id))
    cursor.execute("INSERT INTO rating_history (client_id, old_rating, new_rating, reason) VALUES (?, ?, ?, ?)",
                   (client_id, old_r, new_r, reason))
    cursor.execute("INSERT INTO action_log (admin_username, action_text) VALUES (?, ?)",
                   (admin, f"Изменен рейтинг клиента ID {client_id} на {amount}"))
    conn.commit()
    conn.close()
    return new_r

def db_add_violation(client_id, type_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT penalty_points, name FROM violation_types WHERE id=?", (type_id,))
    penalty, v_name = cursor.fetchone()

    cursor.execute("SELECT current_rating FROM ratings WHERE client_id=?", (client_id,))
    old_r = cursor.fetchone()[0]
    new_r = max(0, min(100, old_r - penalty))
    cursor.execute("UPDATE ratings SET current_rating=? WHERE client_id=?", (new_r, client_id))
    cursor.execute("INSERT INTO violations (client_id, type_id) VALUES (?, ?)", (client_id, type_id))
    cursor.execute("INSERT INTO rating_history (client_id, old_rating, new_rating, reason) VALUES (?, ?, ?, ?)",
                   (client_id, old_r, new_r, f"Нарушение: {v_name}"))
    cursor.execute("INSERT INTO notes (client_id, note_text) VALUES (?, ?)",
                   (client_id, f"Штраф: {v_name} (-{penalty} Pts)"))
    conn.commit()
    conn.close()


def db_instant_block(client_id, reason, admin):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT current_rating FROM ratings WHERE client_id=?", (client_id,))
    old_r = cursor.fetchone()[0]
    cursor.execute("UPDATE ratings SET current_rating=0 WHERE client_id=?", (client_id,))
    cursor.execute("INSERT INTO rating_history (client_id, old_rating, new_rating, reason) VALUES (?, ?, 0, ?)",
                   (client_id, old_r, f"ЭКСТРЕННЫЙ БАН: {reason}"))
    cursor.execute("INSERT INTO notes (client_id, note_text) VALUES (?, ?)",
                   (client_id, "🚨 АДМИНИСТРАТОР ПОСТАВИЛ МГНОВЕННЫЙ БАН!"))
    cursor.execute("INSERT INTO action_log (admin_username, action_text) VALUES (?, ?)",
                   (admin, f"Мгновенный бан клиента ID {client_id}"))
    conn.commit()
    conn.close()


def db_add_note(client_id, text):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notes (client_id, note_text) VALUES (?, ?)", (client_id, text))
    conn.commit()
    conn.close()


def db_get_blocked():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT c.name, c.phone, r.current_rating FROM clients c JOIN ratings r ON c.id = r.client_id WHERE r.is_blocked = 1")
    res = cursor.fetchall()
    conn.close()
    return res

def get_risk_zone_clients():
    conn = sqlite3.connect(DB_NAME)
    query = """
        SELECT c.id, c.name, c.phone, r.current_rating 
        FROM clients c
        JOIN ratings r ON c.id = r.client_id
        WHERE r.current_rating <= 70
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def db_unblock_guest(client_id, admin):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Узнаем текущий рейтинг перед разблокировкой для истории
    cursor.execute("SELECT current_rating FROM ratings WHERE client_id=?", (client_id,))
    old_r = cursor.fetchone()[0]

    # Возвращаем рейтинг на 100 и снимаем блокировку
    cursor.execute("UPDATE ratings SET current_rating=100, is_blocked=0 WHERE client_id=?", (client_id,))

    # Пишем в историю изменений и логи
    cursor.execute(
        "INSERT INTO rating_history (client_id, old_rating, new_rating, reason) VALUES (?, ?, 100, 'АМНИСТИЯ: Разблокировка администратором')",
        (client_id, old_r))
    cursor.execute(
        "INSERT INTO notes (client_id, note_text) VALUES (?, '🟢 Администратор снял блокировку. Рейтинг восстановлен до 100 Pts.')",
        (client_id,))
    cursor.execute("INSERT INTO action_log (admin_username, action_text) VALUES (?, ?)",
                   (admin, f"Разблокирован клиент ID {client_id}"))

    conn.commit()
    conn.close()


def db_deposit_balance(client_id, amount, admin):
    import sqlite3
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Посмотрим баланс ДО
    cursor.execute("SELECT balance FROM clients WHERE id = ?", (client_id,))
    old_bal = cursor.fetchone()[0]
    print(f"DEBUG: Баланс ДО обновления: {old_bal}")

    # 2. Выполняем обновление
    cursor.execute("UPDATE clients SET balance = balance + ? WHERE id = ?", (float(amount), client_id))

    # 3. ПОДТВЕРЖДАЕМ ИЗМЕНЕНИЯ
    conn.commit()

    # 4. Посмотрим баланс ПОСЛЕ
    cursor.execute("SELECT balance FROM clients WHERE id = ?", (client_id,))
    new_bal = cursor.fetchone()[0]
    print(f"DEBUG: Баланс ПОСЛЕ обновления: {new_bal}")

    conn.close()

def db_get_products(category=None, search_text=""):
    import sqlite3
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    query = "SELECT id, name, price, category FROM products WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)
    if search_text:
        query += " AND name LIKE ?"
        params.append(f"%{search_text}%")

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "price": r[2], "category": r[3]} for r in rows]

def get_violations_report():
    conn = sqlite3.connect(DB_NAME)
    # Выбираем тех, у кого больше 3 нарушений (или просто лог всех действий)
    query = """
        SELECT admin_username, action_text, created_at 
        FROM action_log 
        ORDER BY created_at DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def db_buy_product(client_id, product_id, quantity, admin):
    import sqlite3
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT name, price FROM products WHERE id = ?", (product_id,))
        prod = cursor.fetchone()
        if not prod:
            return {"success": False, "error": "Товар не найден"}

        p_name, p_price = prod
        total_cost = p_price * quantity
        cursor.execute("SELECT balance, name FROM clients WHERE id = ?", (client_id,))
        client = cursor.fetchone()
        if not client:
            return {"success": False, "error": "Гость не найден в системе. Сначала найдите гостя во вкладке 'Гости'!"}

        current_balance, client_name = client

        if current_balance < total_cost:
            return {"success": False,
                    "error": f"Недостаточно средств! Нужно: {total_cost} руб. На балансе: {current_balance} руб."}

        # Списываем средства
        cursor.execute("UPDATE clients SET balance = balance - ? WHERE id = ?", (total_cost, client_id))

        # Начисляем немного бонусов за покупку (кэшбек 5%)
        bonus_gain = int(total_cost * 0.05)
        if bonus_gain > 0:
            cursor.execute("UPDATE clients SET bonuses = bonuses + ? WHERE id = ?", (bonus_gain, client_id))

        # Добавляем лог в примечания клиента
        cursor.execute("INSERT INTO notes (client_id, note_text) VALUES (?, ?)",
                       (client_id,
                        f"🛒 Продажа: {p_name} x{quantity}. Списано {total_cost} руб. Начислено +{bonus_gain} ★"))

        # Логируем действие админа
        cursor.execute("INSERT INTO action_log (admin_username, action_text) VALUES (?, ?)",
                       (admin, f"Продал товар '{p_name}' x{quantity} клиенту {client_name} (ID: {client_id})"))

        conn.commit()
        return {"success": True, "new_balance": current_balance - total_cost}
    except Exception as e:
        conn.rollback()
        return {"success": False, "error": str(e)}
    finally:
        conn.close()

