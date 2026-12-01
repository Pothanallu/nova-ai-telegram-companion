from app.database.db import get_connection


def add_relationship(user_id, person_name, relationship="", notes=""):
    if not person_name or not str(person_name).strip():
        return None
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (user_id,))
        cursor.execute(
            """
            INSERT INTO relationships (telegram_id, person_name, relationship, notes)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, person_name.strip(), relationship.strip(), notes.strip())
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_relationships(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, person_name, relationship, notes
            FROM relationships
            WHERE telegram_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        )
        return cursor.fetchall()
    finally:
        conn.close()