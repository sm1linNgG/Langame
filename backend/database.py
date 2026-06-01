import sqlite3

DB_NAME = "club_data.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Основные таблицы
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE,
            name TEXT,
            status TEXT DEFAULT 'Свободен',
            balance REAL DEFAULT 0.0,
            bonuses INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ratings (
            client_id INTEGER PRIMARY KEY, 
            current_rating INTEGER DEFAULT 100, 
            is_blocked INTEGER DEFAULT 0, 
            FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE
        )
    ''')

    cursor.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value INTEGER)")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS administrators (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS violation_types (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, penalty_points INTEGER)")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS violations (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER, type_id INTEGER, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE, FOREIGN KEY(type_id) REFERENCES violation_types(id))")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS rating_history (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER, old_rating INTEGER, new_rating INTEGER, reason TEXT, changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE)")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER, note_text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE)")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS action_log (id INTEGER PRIMARY KEY AUTOINCREMENT, admin_username TEXT, action_text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, price REAL NOT NULL, category TEXT NOT NULL)")

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_clients_phone ON clients(phone);")

    # 2. Триггер для авто-блокировки
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS trg_auto_block
        AFTER UPDATE OF current_rating ON ratings
        BEGIN
            UPDATE ratings 
            SET is_blocked = CASE WHEN NEW.current_rating <= 50 THEN 1 ELSE 0 END
            WHERE client_id = NEW.client_id;
        END;
    """)

    # 3. Наполнение данными
    cursor.execute("INSERT OR IGNORE INTO administrators (username, password) VALUES ('admin', 'admin123')")

    test_products = [
        ("сникерс", 160.0, "Товары"), ("круассаны", 160.0, "Товары"),
        ("чипсы а4", 160.0, "Товары"), ("сэндвич", 160.0, "Товары"),
        ("Энергетик Adrenaline Rush 0.44л", 180.0, "Товары"), ("печать", 10.0, "Услуги"),
        ("энергетик тру гуль", 250.0, "товары")
    ]
    cursor.executemany("INSERT OR IGNORE INTO products (name, price, category) VALUES (?, ?, ?)", test_products)

    real_violations = [
        (1, "Удары по девайсам / столу )", 15),
        (2, "повышение голоса / не подобающие общение", 30),
        (3, "Мат и крики на весь зал / Оскорбления", 10),
        (4, "Скачивание торрентов / Майнеров на ПК", 40),
        (5, "Попытка уйти без оплаты (Бар / Время)", 50)
    ]
    cursor.executemany("INSERT OR REPLACE INTO violation_types (id, name, penalty_points) VALUES (?, ?, ?)",
                       real_violations)

    # 4. Создаем клиентов, если таблица пуста
    cursor.execute("SELECT COUNT(*) FROM clients")
    if cursor.fetchone()[0] == 0:
        names = ["Курсед романов", "Алла пугачева", "Эксл Демонов", "Рина Итоши", "Глеб Борисович","Сергей Пират",
                 "Алексей Зитракс","ростикфейскид","надя будлаева","Кирилл бедлов","Ксюша руденковна","Милана стар",
                 "Настяк Ермак","Козлова лова","Адриана Пигорева","артур пирожков","лапотища микурдо","Альфредо Рфжков",
                 "леон с кенади","ада вонг","ребекка чамберс","Хермиус мора","Ахс Игорь","тим спирт"]
        for i in range(1, 50):
            cursor.execute("INSERT INTO clients (phone, name) VALUES (?, ?)",
                           (f"+799900000{i:02d}", names[i % len(names)]))
            c_id = cursor.lastrowid
            cursor.execute("INSERT INTO ratings (client_id, current_rating) VALUES (?, 100)", (c_id,))

    conn.commit()
    conn.close()