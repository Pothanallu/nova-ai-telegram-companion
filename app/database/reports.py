from app.database.db import get_connection


def save_report(
    user_id,
    report_text
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO reports
        (user_id, report_text)
        VALUES (?, ?)
        """,
        (
            user_id,
            report_text
        )
    )

    conn.commit()
    conn.close()