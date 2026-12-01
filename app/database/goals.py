from app.database.db import get_connection


def add_goal(user_id, title, description=""):
    if not title or not str(title).strip():
        return None
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            """
            INSERT INTO goals (telegram_id, title, description, status, progress)
            VALUES (?, ?, ?, 'active', 0)
            """,
            (user_id, title.strip(), description.strip())
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_goals(user_id, status="active"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        if status:
            cursor.execute(
                """
                SELECT id, title, description, status, progress, created_at
                FROM goals
                WHERE telegram_id = ? AND status = ?
                ORDER BY id DESC
                """,
                (user_id, status)
            )
        else:
            cursor.execute(
                """
                SELECT id, title, description, status, progress, created_at
                FROM goals
                WHERE telegram_id = ?
                ORDER BY id DESC
                """,
                (user_id,)
            )
        return cursor.fetchall()
    finally:
        conn.close()


def update_goal_progress(user_id, goal_id, progress):
    progress = max(0, min(100, int(progress)))
    status = "completed" if progress == 100 else "active"
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE goals
            SET progress = ?,
                status = ?,
                completed_at = CASE WHEN ? = 100 THEN CURRENT_TIMESTAMP ELSE NULL END
            WHERE id = ? AND telegram_id = ?
            """,
            (progress, status, progress, goal_id, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def build_goals_context(user_id):
    rows = get_goals(user_id, status="active")
    if not rows:
        return ""
    lines = ["Active User Goals:"]
    for row in rows[:5]:
        lines.append(f"- {row['title']} ({row['progress']}% done)")
    return "\n".join(lines)