from app.database.db import get_connection


def get_settings(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (user_id,))
        cursor.execute("INSERT OR IGNORE INTO settings (telegram_id) VALUES (?)", (user_id,))
        conn.commit()
        cursor.execute(
            """
            SELECT memory_enabled, daily_checkins, reply_style, personality_mode, timezone
            FROM settings
            WHERE telegram_id = ?
            """,
            (user_id,)
        )
        return cursor.fetchone()
    finally:
        conn.close()


def update_setting(user_id, field, value):
    allowed = {"memory_enabled", "daily_checkins", "reply_style", "personality_mode", "timezone"}
    if field not in allowed:
        raise ValueError(f"Invalid setting field: {field}")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO settings (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            f"UPDATE settings SET {field} = ? WHERE telegram_id = ?",
            (value, user_id)
        )
        conn.commit()
    finally:
        conn.close()