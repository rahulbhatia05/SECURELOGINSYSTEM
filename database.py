import sqlite3
from datetime import datetime

def create_database():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_locked INTEGER DEFAULT 0,
            failed_attempts INTEGER DEFAULT 0,
            lock_time TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            status TEXT,
            time TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("Database created successfully!")

create_database()
