import sqlite3
import os
import sys
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# ФУНКЦИЯ ДЛЯ ПРАВИЛЬНОГО ПУТИ К БАЗЕ ДАННЫХ
def get_base_dir():
    """Возвращает правильную папку для БД:
       - Если запущено из EXE: папка, где лежит EXE
       - Если запущено из PY: папка, где лежит app.py
    """
    if getattr(sys, 'frozen', False):
        # Запущено из EXE (PyInstaller)
        return os.path.dirname(sys.executable)
    else:
        # Запущено из Python (разработка)
        return os.path.dirname(os.path.abspath(__file__))

# Путь к базе данных
BASE_DIR = get_base_dir()
DB_PATH = os.path.join(BASE_DIR, 'wishlist.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Создает таблицу, если её нет"""
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS wishes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price TEXT,
            link TEXT,
            description TEXT,
            status TEXT,
            image_url TEXT
        )
    ''')
    conn.commit()
    conn.close()
    print(f"✅ База данных: {DB_PATH}")

@app.route('/', methods=['GET', 'POST'])
def index():
    # Убеждаемся, что таблица существует при каждом запросе
    init_db()

    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form.get('name', '')
        price = request.form.get('price', 0)
        link = request.form.get('link', '')
        desc = request.form.get('description', '')
        status = request.form.get('status', 'Хочу')
        image_url = request.form.get('image_url', '')

        if name:
            conn.execute(
                'INSERT INTO wishes (name, price, link, description, status, image_url) VALUES (?, ?, ?, ?, ?, ?)',
                (name, price, link, desc, status, image_url))
            conn.commit()
        return redirect(url_for('index'))

    wishes = conn.execute('SELECT * FROM wishes ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('index.html', wishes=wishes)

@app.route('/delete/<int:id>')
def delete(id):
    init_db()
    conn = get_db_connection()
    conn.execute('DELETE FROM wishes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    init_db()
    new_status = request.form.get('status')
    conn = get_db_connection()
    conn.execute('UPDATE wishes SET status = ? WHERE id = ?', (new_status, id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
