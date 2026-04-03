import sqlite3

db_name = 'messages.db'
def get_connection():
    return sqlite3.connect(db_name)
def create_tables():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_email TEXT NOT NULL,  
    receiver_email TEXT NOT NULL, 
    message TEXT NOT NULL,       
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP 
)
        ''')
        conn.commit()
def add_message(sender_email, receiver_email, message):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_messages (sender_email, receiver_email, message)
            VALUES (?, ?, ?)
        ''', (sender_email, receiver_email, message))
        conn.commit()

def send_private_message(sender, receiver, text):
    with sqlite3.connect('messages.db') as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_messages (sender_email, receiver_email, message) VALUES (?, ?, ?)",
            (sender, receiver, text)
        )
        conn.commit()
def get_chat_history(user1, user2):
    with sqlite3.connect('messages.db') as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT sender_email, message, timestamp 
            FROM chat_messages 
            WHERE (sender_email = ? AND receiver_email = ?) 
               OR (sender_email = ? AND receiver_email = ?)
            ORDER BY timestamp ASC
        """, (user1, user2, user2, user1))
        return cursor.fetchall()