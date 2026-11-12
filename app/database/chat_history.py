from app.database.db import get_connection


MAX_HISTORY_PER_USER = 50


# ==========================================
# SAVE CHAT MESSAGE
# ==========================================

def save_chat_message(
    user_id,
    role,
    message
):
    if not message or not str(message).strip():
        return

    clean_message = str(message).strip()
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO chat_history
            (telegram_id, role, message)
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                role,
                clean_message
            )
        )

        # Update analytics counter when the user sends a message
        if role == "user":
            cursor.execute(
                """
                UPDATE analytics
                SET messages_sent = messages_sent + 1,
                    last_message = CURRENT_TIMESTAMP
                WHERE telegram_id = ?
                """,
                (user_id,)
            )

        # Keep only the latest MAX_HISTORY_PER_USER messages per user
        cursor.execute(
            """
            DELETE FROM chat_history
            WHERE telegram_id = ?
              AND id NOT IN (
                  SELECT id
                  FROM chat_history
                  WHERE telegram_id = ?
                  ORDER BY id DESC
                  LIMIT ?
              )
            """,
            (user_id, user_id, MAX_HISTORY_PER_USER)
        )

        conn.commit()

    finally:
        conn.close()


# ==========================================
# GET RECENT MESSAGES
# ==========================================

def get_recent_messages(
    user_id,
    limit=10
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT role, message
            FROM chat_history
            WHERE telegram_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                user_id,
                limit
            )
        )

        rows = cursor.fetchall()

        return list(reversed(rows))

    finally:
        conn.close()