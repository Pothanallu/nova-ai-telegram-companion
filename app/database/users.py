from app.database.db import get_connection


# ==========================================
# Create User
# ==========================================

def create_user_if_not_exists(
    telegram_id,
    first_name,
    username
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users
            (
                telegram_id,
                first_name,
                username
            )
            VALUES (?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                first_name = excluded.first_name,
                username = excluded.username,
                last_seen = CURRENT_TIMESTAMP
            """,
            (
                telegram_id,
                first_name,
                username
            )
        )

        cursor.execute(
            """
            INSERT OR IGNORE INTO settings (telegram_id)
            VALUES (?)
            """,
            (telegram_id,)
        )

        cursor.execute(
            """
            INSERT OR IGNORE INTO profiles (telegram_id)
            VALUES (?)
            """,
            (telegram_id,)
        )

        cursor.execute(
            """
            INSERT OR IGNORE INTO analytics (telegram_id)
            VALUES (?)
            """,
            (telegram_id,)
        )

        conn.commit()

    finally:
        conn.close()


# ==========================================
# Update Last Seen
# ==========================================

def update_last_seen(telegram_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE users
            SET last_seen = CURRENT_TIMESTAMP
            WHERE telegram_id = ?
            """,
            (telegram_id,)
        )

        conn.commit()

    finally:
        conn.close()


# ==========================================
# Get User
# ==========================================

def get_user(telegram_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                telegram_id,
                first_name,
                username,
                memory_enabled,
                created_at,
                last_seen
            FROM users
            WHERE telegram_id = ?
            """,
            (telegram_id,)
        )

        return cursor.fetchone()

    finally:
        conn.close()