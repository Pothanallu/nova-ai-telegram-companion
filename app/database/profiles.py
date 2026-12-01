from app.database.db import get_connection


def get_profile(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT bio, occupation, education, location, favorite_topics, updated_at
            FROM profiles
            WHERE telegram_id = ?
            """,
            (user_id,)
        )
        return cursor.fetchone()
    finally:
        conn.close()


def update_profile_field(user_id, field, value):
    allowed = {"bio", "occupation", "education", "location", "favorite_topics"}
    if field not in allowed:
        raise ValueError(f"Invalid profile field: {field}")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (user_id,))
        cursor.execute("INSERT OR IGNORE INTO profiles (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            f"""
            UPDATE profiles
            SET {field} = ?, updated_at = CURRENT_TIMESTAMP
            WHERE telegram_id = ?
            """,
            (str(value).strip(), user_id)
        )
        conn.commit()
    finally:
        conn.close()