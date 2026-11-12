from app.database.db import get_connection


# ==========================================
# SAVE REPORT
# ==========================================

def save_report(
    user_id,
    report_text
):
    if not report_text or not str(report_text).strip():
        return

    clean_text = str(report_text).strip()
    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Ensure user exists so foreign key constraint always succeeds
        cursor.execute(
            """
            INSERT OR IGNORE INTO users (telegram_id)
            VALUES (?)
            """,
            (user_id,)
        )

        cursor.execute(
            """
            INSERT INTO reports
            (telegram_id, report_text)
            VALUES (?, ?)
            """,
            (
                user_id,
                clean_text
            )
        )

        conn.commit()

    finally:
        conn.close()


# ==========================================
# GET USER REPORTS
# ==========================================

def get_user_reports(user_id, limit=20):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, report_text, created_at
            FROM reports
            WHERE telegram_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit)
        )

        return cursor.fetchall()

    finally:
        conn.close()