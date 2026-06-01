import pandas as pd
from flask import Flask, request, jsonify
from backend.database import init_db
import backend.models as models
from flask import send_file
import io

app = Flask(__name__)

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    success = models.check_admin(data['username'], data['password'])
    return jsonify({"success": success})


@app.route('/api/search', methods=['GET'])
def search_client():
    text = request.args.get('text', '')
    res, notes = models.search_client_by_db(text)

    if res and len(res) >= 8:  # Проверяем, что пришло хотя бы 8 полей
        return jsonify({
            "found": True,
            "id": res[0], "phone": res[1], "name": res[2],
            "rating": res[3], "is_blocked": res[4], "status": res[5],
            "balance": res[6], "bonuses": res[7],
            "notes": notes
        })
    return jsonify({"found": False})

@app.route('/api/modify_rating', methods=['POST'])
def modify_rating():
    data = request.json
    new_r = models.db_modify_rating(data['client_id'], data['amount'], data['reason'], data['admin'])
    return jsonify({"success": True, "new_rating": new_r})

@app.route('/api/add_violation', methods=['POST'])
def add_violation():
    data = request.json
    models.db_add_violation(data['client_id'], data['type_id'])
    return jsonify({"success": True})


@app.route('/api/instant_block', methods=['POST'])
def instant_block():
    data = request.get_json()  # Используй get_json() вместо request.json

    # Безопасное извлечение данных
    client_id = data.get('client_id')
    reason = data.get('reason', 'Нет причины')  # Если ключа нет, поставит "Нет причины"
    admin = data.get('admin', 'admin')

    if client_id is None:
        return jsonify({"success": False, "error": "Нет ID клиента"}), 400

    models.db_instant_block(client_id, reason, admin)
    return jsonify({"success": True})

@app.route('/api/add_note', methods=['POST'])
def add_note():
    data = request.json
    models.db_add_note(data['client_id'], data['text'])
    return jsonify({"success": True})

@app.route('/api/blocked', methods=['GET'])
def blocked():
    res = models.db_get_blocked()
    return jsonify({"blocked": res})

if __name__ == '__main__':
    init_db()
    app.run(port=5000, debug=False)

@app.route('/api/unblock', methods=['POST'])
def unblock_guest():
    data = request.json
    models.db_unblock_guest(data['client_id'], data['admin'])
    return jsonify({"success": True})

@app.route('/api/deposit', methods=['POST'])
def deposit_balance():
    data = request.json
    print(f"DEBUG: Пришел запрос на депозит: {data}") # ЭТО ВАЖНО
    amount = float(data.get('amount', 0))
    models.db_deposit_balance(data['client_id'], amount, data['admin'])
    return jsonify({"success": True})


@app.route('/api/products', methods=['GET'])
def get_products():
    category = request.args.get('category', None)
    search = request.args.get('search', '')
    res = models.db_get_products(category, search)
    return jsonify(res)


@app.route('/api/buy', methods=['POST'])
def buy_product():
    data = request.json
    # Защита на случай, если администратор забыл выбрать гостя
    if not data.get('client_id'):
        return jsonify({"success": False, "error": "Сначала выберите/найдите активного гостя во вкладке 'Гости'!"})

    res = models.db_buy_product(data['client_id'], data['product_id'], data['quantity'], data['admin'])
    return jsonify(res)


@app.route('/api/report/risk_zone', methods=['GET'])
def download_risk_report():
    try:
        df = models.get_risk_zone_clients()
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Зона риска')
        output.seek(0)
        return send_file(output, download_name="risk_zone.xlsx", as_attachment=True)
    except Exception as e:
        print(f"ОШИБКА СЕРВЕРА: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/report/violations', methods=['GET'])
def download_violations_report():
    try:
        df = models.get_violations_report()
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Нарушения')
        output.seek(0)
        return send_file(output, download_name="violations_report.xlsx", as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 500