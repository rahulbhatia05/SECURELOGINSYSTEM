import sqlite3
import bcrypt
from datetime import datetime, timedelta

def register_user(username, password):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # Hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)

    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                       (username, hashed))
        conn.commit()
        print(f"User '{username}' registered successfully!")
    except sqlite3.IntegrityError:
        print("Username already exists. Try a different one.")

    conn.close()

def login_user(username, password):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()

    if not user:
        print("User not found!")
        conn.close()
        return

    is_locked = user[3]
    failed_attempts = user[4]
    lock_time = user[5]

    # Check if account is locked
    if is_locked:
        lock_dt = datetime.strptime(lock_time, "%Y-%m-%d %H:%M:%S")
        unlock_dt = lock_dt + timedelta(minutes=15)
        if datetime.now() < unlock_dt:
            remaining = int((unlock_dt - datetime.now()).total_seconds() / 60)
            print(f"Account is locked! Try again in {remaining} minute(s).")
            conn.close()
            return
        else:
            # Unlock account
            cursor.execute("UPDATE users SET is_locked=0, failed_attempts=0, lock_time=NULL WHERE username=?", (username,))
            conn.commit()

    # Check password
    stored_hash = user[2]
    if bcrypt.checkpw(password.encode(), stored_hash):
        cursor.execute("UPDATE users SET failed_attempts=0 WHERE username=?", (username,))
        conn.commit()
        log_attempt(cursor, conn, username, "SUCCESS")
        print(f"Welcome, {username}! Login successful.")
    else:
        failed_attempts += 1
        if failed_attempts >= 5:
            cursor.execute("UPDATE users SET failed_attempts=?, is_locked=1, lock_time=? WHERE username=?",
                           (failed_attempts, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), username))
            print("Too many failed attempts! Account locked for 15 minutes.")
        else:
            cursor.execute("UPDATE users SET failed_attempts=? WHERE username=?",
                           (failed_attempts, username))
            print(f"Wrong password! {5 - failed_attempts} attempt(s) remaining.")

        conn.commit()
        log_attempt(cursor, conn, username, "FAILED")

    conn.close()

def log_attempt(cursor, conn, username, status):
    cursor.execute("INSERT INTO logs (username, status, time) VALUES (?, ?, ?)",
                   (username, status, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()

def view_logs():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM logs")
    logs = cursor.fetchall()
    print("\n--- Login Attempt Logs ---")
    for log in logs:
        print(f"ID:{log[0]} | User:{log[1]} | Status:{log[2]} | Time:{log[3]}")
    conn.close()
