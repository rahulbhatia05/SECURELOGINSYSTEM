import tkinter as tk
from tkinter import messagebox
from auth import register_user, login_user, view_logs
import sqlite3
import bcrypt
from datetime import datetime, timedelta

def register():
    username = entry_username.get()
    password = entry_password.get()
    if username == "" or password == "":
        messagebox.showwarning("Warning", "Please enter username and password!")
        return
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed))
        conn.commit()
        messagebox.showinfo("Success", f"User '{username}' registered successfully!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists!")
    conn.close()

def login():
    username = entry_username.get()
    password = entry_password.get()
    if username == "" or password == "":
        messagebox.showwarning("Warning", "Please enter username and password!")
        return
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if not user:
        messagebox.showerror("Error", "User not found!")
        conn.close()
        return
    is_locked = user[3]
    failed_attempts = user[4]
    lock_time = user[5]
    if is_locked:
        lock_dt = datetime.strptime(lock_time, "%Y-%m-%d %H:%M:%S")
        unlock_dt = lock_dt + timedelta(minutes=15)
        if datetime.now() < unlock_dt:
            remaining = int((unlock_dt - datetime.now()).total_seconds() / 60)
            messagebox.showerror("Locked", f"Account locked! Try again in {remaining} minute(s).")
            conn.close()
            return
        else:
            cursor.execute("UPDATE users SET is_locked=0, failed_attempts=0, lock_time=NULL WHERE username=?", (username,))
            conn.commit()
    stored_hash = user[2]
    if bcrypt.checkpw(password.encode(), stored_hash):
        cursor.execute("UPDATE users SET failed_attempts=0 WHERE username=?", (username,))
        conn.commit()
        cursor.execute("INSERT INTO logs (username, status, time) VALUES (?, ?, ?)",
                       (username, "SUCCESS", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        messagebox.showinfo("Welcome", f"Welcome, {username}! Login successful.")
    else:
        failed_attempts += 1
        if failed_attempts >= 5:
            cursor.execute("UPDATE users SET failed_attempts=?, is_locked=1, lock_time=? WHERE username=?",
                           (failed_attempts, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), username))
            messagebox.showerror("Locked", "Too many failed attempts! Account locked for 15 minutes.")
        else:
            cursor.execute("UPDATE users SET failed_attempts=? WHERE username=?", (failed_attempts, username))
            messagebox.showerror("Error", f"Wrong password! {5 - failed_attempts} attempt(s) remaining.")
        conn.commit()
        cursor.execute("INSERT INTO logs (username, status, time) VALUES (?, ?, ?)",
                       (username, "FAILED", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
    conn.close()

def show_logs():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM logs")
    logs = cursor.fetchall()
    conn.close()
    log_window = tk.Toplevel(root)
    log_window.title("Login Logs")
    log_window.geometry("500x300")
    log_window.configure(bg="#1e1e2e")
    tk.Label(log_window, text="Login Attempt Logs", font=("Arial", 14, "bold"),
             bg="#1e1e2e", fg="white").pack(pady=10)
    text = tk.Text(log_window, bg="#2e2e3e", fg="white", font=("Courier", 10))
    text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    for log in logs:
        text.insert(tk.END, f"ID:{log[0]} | User:{log[1]} | Status:{log[2]} | Time:{log[3]}\n")

# Main Window
root = tk.Tk()
root.title("Secure Login System")
root.geometry("400x350")
root.configure(bg="#1e1e2e")
root.resizable(False, False)

tk.Label(root, text="Secure Login System", font=("Arial", 18, "bold"),
         bg="#1e1e2e", fg="#00ff99").pack(pady=20)

tk.Label(root, text="Username", bg="#1e1e2e", fg="white", font=("Arial", 11)).pack()
entry_username = tk.Entry(root, font=("Arial", 12), width=25)
entry_username.pack(pady=5)

tk.Label(root, text="Password", bg="#1e1e2e", fg="white", font=("Arial", 11)).pack()
entry_password = tk.Entry(root, font=("Arial", 12), width=25, show="*")
entry_password.pack(pady=5)

tk.Button(root, text="Register", font=("Arial", 12), bg="#00ff99", fg="black",
          width=15, command=register).pack(pady=8)
tk.Button(root, text="Login", font=("Arial", 12), bg="#0099ff", fg="white",
          width=15, command=login).pack(pady=4)
tk.Button(root, text="View Logs", font=("Arial", 12), bg="#ff6600", fg="white",
          width=15, command=show_logs).pack(pady=4)

root.mainloop()
