from app.database.db import get_connection


def create_user_if_not_exists(
    user_id,
    first_name,
    username
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO users
        (
            user_id,
            first_name,
            username
        )
        VALUES (?, ?, ?)
        """,
        (
            user_id,
            first_name,
            username
        )
    )

    conn.commit()
    conn.close()