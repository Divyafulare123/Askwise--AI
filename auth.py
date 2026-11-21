
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE = "users.db"


def get_connection():
    return sqlite3.connect(DATABASE)


def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)


def register_user(email, password):
    email = email.strip().lower()

    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (email, password) VALUES (?, ?)",
                (email, generate_password_hash(password))
            )
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "This email is already registered."


def verify_user(email, password):
    email = email.strip().lower()

    with get_connection() as conn:
        user = conn.execute(
            "SELECT id, email, password FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    if user and check_password_hash(user[2], password):
        return user[0], user[1]

    return None