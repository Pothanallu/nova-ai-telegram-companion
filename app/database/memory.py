from app.database.db import get_connection
from collections import defaultdict

SINGLE_VALUE_TYPES = {
    "name",
    "age",
    "city",
    "profession",
    "goal"
}

MULTI_VALUE_TYPES = {
    "interest",
    "skill",
    "favorite_movie",
    "favorite_food",
    "favorite_genre",
    "hobby"
}

def save_user(user_id, first_name, username):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR IGNORE INTO users
    (user_id, first_name, username)
    VALUES (?, ?, ?)
    """, (user_id, first_name, username))

    conn.commit()
    conn.close()

def save_memory(user_id, memory_type, memory_value):

    conn = get_connection()
    cursor = conn.cursor()

    # Single-value memories
    if memory_type in SINGLE_VALUE_TYPES:

        cursor.execute(
            """
            DELETE FROM memories
            WHERE user_id = ?
            AND memory_type = ?
            """,
            (user_id, memory_type)
        )

        cursor.execute(
            """
            INSERT INTO memories
            (user_id, memory_type, memory_value)
            VALUES (?, ?, ?)
            """,
            (user_id, memory_type, memory_value)
        )

    # Multi-value memories
    else:

        cursor.execute(
            """
            SELECT 1
            FROM memories
            WHERE user_id = ?
            AND memory_type = ?
            AND LOWER(memory_value) = LOWER(?)
            """,
            (user_id, memory_type, memory_value)
        )

        exists = cursor.fetchone()

        if not exists:

            cursor.execute(
                """
                INSERT INTO memories
                (user_id, memory_type, memory_value)
                VALUES (?, ?, ?)
                """,
                (user_id, memory_type, memory_value)
            )

    conn.commit()
    conn.close()

def get_memories(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT memory_type, memory_value
    FROM memories
    WHERE user_id = ?
    ORDER BY created_at DESC
    LIMIT 20
    """, (user_id,))

    rows = cursor.fetchall()

    conn.close()

    return rows

def delete_user_data(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM memories WHERE user_id = ?",
        (user_id,)
    )

    cursor.execute(
        "DELETE FROM users WHERE user_id = ?",
        (user_id,)
    )

    conn.commit()
    conn.close()

def get_user_memories(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT memory_type, memory_value
        FROM memories
        WHERE user_id = ?
        """,
        (user_id,)
    )

    data = cursor.fetchall()

    conn.close()

    return data

def save_or_update_memory(
    user_id,
    memory_type,
    memory_value
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM memories
        WHERE user_id = ?
        AND memory_type = ?
        """,
        (user_id, memory_type)
    )

    cursor.execute(
        """
        INSERT INTO memories
        (user_id, memory_type, memory_value)
        VALUES (?, ?, ?)
        """,
        (user_id, memory_type, memory_value)
    )

    conn.commit()
    conn.close()

def save_unique_memory(user_id, memory_type, memory_value):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT 1
        FROM memories
        WHERE user_id=?
        AND memory_type=?
        AND LOWER(memory_value)=LOWER(?)
        """,
        (user_id, memory_type, memory_value)
    )

    exists = cursor.fetchone()

    if not exists:

        cursor.execute(
            """
            INSERT INTO memories
            (user_id, memory_type, memory_value)
            VALUES (?, ?, ?)
            """,
            (user_id, memory_type, memory_value)
        )

    conn.commit()
    conn.close()

def build_memory_context(user_id):

    memories = get_user_memories(user_id)

    grouped = defaultdict(list)

    for memory_type, memory_value in memories:
        grouped[memory_type].append(memory_value)

    context = "Known User Information:\n\n"

    # Single value memories
    if grouped.get("name"):
        context += f"Name: {grouped['name'][-1]}\n"

    if grouped.get("age"):
        context += f"Age: {grouped['age'][-1]}\n"

    if grouped.get("city"):
        context += f"City: {grouped['city'][-1]}\n"

    if grouped.get("profession"):
        context += f"Profession: {grouped['profession'][-1]}\n"

    if grouped.get("goal"):
        context += f"Goal: {grouped['goal'][-1]}\n"

    # Multi value memories

    if grouped.get("interest"):

        context += "\nInterests:\n"

        for item in grouped["interest"]:
            context += f"- {item}\n"

    if grouped.get("skill"):

        context += "\nSkills:\n"

        for item in grouped["skill"]:
            context += f"- {item}\n"

    if grouped.get("hobby"):

        context += "\nHobbies:\n"

        for item in grouped["hobby"]:
            context += f"- {item}\n"

    if grouped.get("favorite_movie"):

        context += "\nFavorite Movies:\n"

        for item in grouped["favorite_movie"]:
            context += f"- {item}\n"

    if grouped.get("favorite_food"):

        context += "\nFavorite Foods:\n"

        for item in grouped["favorite_food"]:
            context += f"- {item}\n"

    return context

def set_memory_enabled(
    user_id,
    enabled
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET memory_enabled=?
        WHERE user_id=?
        """,
        (
            enabled,
            user_id
        )
    )

    conn.commit()
    conn.close()

def get_memory_enabled(
    user_id
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT memory_enabled
        FROM users
        WHERE user_id=?
        """,
        (user_id,)
    )

    row = cursor.fetchone()

    conn.close()

    return row[0] if row else 1

def get_memory_enabled(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT memory_enabled
        FROM users
        WHERE user_id=?
        """,
        (user_id,)
    )

    row = cursor.fetchone()

    conn.close()

    if row:
        return bool(row[0])

    return True

def set_memory_enabled(
    user_id,
    enabled
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET memory_enabled=?
        WHERE user_id=?
        """,
        (
            1 if enabled else 0,
            user_id
        )
    )

    conn.commit()
    conn.close()