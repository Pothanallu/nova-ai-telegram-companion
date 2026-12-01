from app.database.db import get_connection


def add_life_event(user_id, title, notes="", importance="high", event_date=None):
    if not title or not str(title).strip():
        return None
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            """
            INSERT INTO life_events (telegram_id, title, notes, importance, event_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, title.strip(), notes.strip(), importance, event_date)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_life_events(user_id, limit=5):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, title, notes, importance, event_date, created_at
            FROM life_events
            WHERE telegram_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit)
        )
        return cursor.fetchall()
    finally:
        conn.close()