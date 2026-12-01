from app.database.db import get_connection


def increment_messages(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (user_id,))
        cursor.execute("INSERT OR IGNORE INTO analytics (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            """
            UPDATE analytics
            SET messages_sent = messages_sent + 1,
                days_active = CASE
                    WHEN last_message IS NULL OR DATE(last_message) < DATE('now')
                    THEN days_active + 1
                    ELSE days_active
                END,
                last_message = CURRENT_TIMESTAMP
            WHERE telegram_id = ?
            """,
            (user_id,)
        )
        conn.commit()
    finally:
        conn.close()


def increment_memories(user_id, count=1):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO analytics (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            """
            UPDATE analytics
            SET memories_saved = memories_saved + ?
            WHERE telegram_id = ?
            """,
            (count, user_id)
        )
        conn.commit()
    finally:
        conn.close()


def get_analytics(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT messages_sent, memories_saved, days_active, last_message
            FROM analytics
            WHERE telegram_id = ?
            """,
            (user_id,)
        )
        return cursor.fetchone()
    finally:
        conn.close()