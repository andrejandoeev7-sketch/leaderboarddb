import sqlite3
import requests
import time
from datetime import datetime

# Конфигурация
API_URL = "https://agent-6a00798b2ddfc9f5624--glittery-blini-fc9ca1.netlify.app/api/leaderboard"  # ЗАМЕНИТЕ на актуальный URL вашего API
DB_NAME = "poker_leaderboard.db"
UPDATE_INTERVAL = 300  # 5 минут в секундах

def create_database():
    """Создаёт базу данных и таблицу, если их нет."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leaderboard (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            wins INTEGER DEFAULT 0,
            losses INTEGER DEFAULT 0,
            win_rate REAL DEFAULT 0.0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("База данных и таблица созданы (если не существовали).")

def fetch_leaderboard_data():
    """Запрашивает данные с API."""
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к API: {e}")
        return []

def calculate_win_rate(wins, losses):
    """Вычисляет процент побед."""
    total = wins + losses
    return round(wins / total * 100, 2) if total > 0 else 0.0

def update_database(data):
    """Обновляет базу данных новыми данными."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    for player in data:
        username = player.get("username")
        wins = player.get("wins", 0)
        losses = player.get("losses", 0)
        win_rate = calculate_win_rate(wins, losses)

        cursor.execute('''
            INSERT OR REPLACE INTO leaderboard
            (username, wins, losses, win_rate, last_updated)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, wins, losses, win_rate, datetime.now()))

    conn.commit()
    conn.close()
    print(f"База данных обновлена: {len(data)} игроков.")

def display_leaderboard():
    """Выводит текущую таблицу лидеров из БД."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT username, wins, losses, win_rate, last_updated
        FROM leaderboard
        ORDER BY win_rate DESC, wins DESC
    ''')
    rows = cursor.fetchall()
    conn.close()

    print("\n" + "="*60)
    print("ТАБЛИЦА ЛИДЕРОВ (из базы данных)")
    print("="*60)
    print(f"{'№':<3} {'Игрок':<15} {'Победы':<8} {'Поражения':<10} {'% побед':<8} {'Обновлено'}")
    print("-"*60)

    for idx, row in enumerate(rows, start=1):
        print(f"{idx:<3} {row[0]:<15} {row[1]:<8} {row[2]:<10} {row[3]:<8} {row[4]}")

def main():
    create_database()

    while True:
        print(f"\n[{datetime.now()}] Загружаем данные с API...")
        data = fetch_leaderboard_data()

        if data:
            update_database(data)
            display_leaderboard()
        else:
            print("Не удалось получить данные. Пробуем снова через 5 мин.")

        print(f"Ожидание {UPDATE_INTERVAL} секунд до следующего обновления...")
        time.sleep(UPDATE_INTERVAL)

if __name__ == "__main__":
    main()
