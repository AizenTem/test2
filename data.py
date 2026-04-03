import sqlite3

DB_USERS = "databases.db"
DB_MESSAGES = "messages.db"


def get_connection_users():
    return sqlite3.connect(DB_USERS)


def get_connection_messages():
    return sqlite3.connect(DB_MESSAGES)


def init_db():
    with get_connection_users() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                file_path TEXT NOT NULL
            )
        """)
        conn.commit()


def create_tables():
    with get_connection_messages() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_email TEXT NOT NULL,
                receiver_email TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dialogs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user1 TEXT NOT NULL,
                user2 TEXT NOT NULL
            )
        """)

        conn.commit()


# --- USERS --- #

def add_user(name, age):
    with get_connection_users() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, age) VALUES (?, ?)",
            (name, age),
        )
        conn.commit()


def prover(name, pas):
    with get_connection_users() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM users WHERE name = ? AND age = ?",
            (name, pas),
        )
        return cursor.fetchone() is not None


def check_user_exists(username):
    with get_connection_users() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM users WHERE name = ?", (username,))
        return cursor.fetchone() is not None


# --- PHOTOS --- #

def add_photo(user_name, file_path):
    with get_connection_users() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO photos (user_name, file_path) VALUES (?, ?)",
            (user_name, file_path),
        )
        conn.commit()


def delete_photo(file_path):
    with get_connection_users() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM photos WHERE file_path = ?",
            (file_path,),
        )
        conn.commit()


# --- CHAT --- #

def create_dialog(user1, user2):
    with get_connection_messages() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 1 FROM dialogs 
            WHERE (user1 = ? AND user2 = ?)
               OR (user1 = ? AND user2 = ?)
        """, (user1, user2, user2, user1))

        if cursor.fetchone():
            return

        cursor.execute("""
            INSERT INTO dialogs (user1, user2)
            VALUES (?, ?)
        """, (user1, user2))

        conn.commit()


def get_user_dialogs(username):
    with get_connection_messages() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user1, user2 FROM dialogs
            WHERE user1 = ? OR user2 = ?
        """, (username, username))

        rows = cursor.fetchall()

        dialogs = []
        for u1, u2 in rows:
            dialogs.append(u2 if u1 == username else u1)

        return dialogs


def send_private_message(sender, receiver, text):
    with get_connection_messages() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO chat_messages (sender_email, receiver_email, message)
            VALUES (?, ?, ?)
        """, (sender, receiver, text))
        conn.commit()


def get_chat_history(user1, user2):
    with get_connection_messages() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT sender_email, message, timestamp
            FROM chat_messages
            WHERE (sender_email = ? AND receiver_email = ?)
               OR (sender_email = ? AND receiver_email = ?)
            ORDER BY timestamp ASC
        """, (user1, user2, user2, user1))
        return cursor.fetchall()