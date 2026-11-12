from collections import defaultdict
from app.database.db import get_connection


# ==========================================
# MEMORY CATEGORIES
# ==========================================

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
    "favorite_subject",
    "favorite_movie",
    "favorite_food",
    "favorite_genre",
    "hobby"
}


# ==========================================
# CREATE USER
# ==========================================

def save_user(user_id, first_name, username):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users
            (telegram_id, first_name, username)
            VALUES (?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                first_name = excluded.first_name,
                username = excluded.username,
                last_seen = CURRENT_TIMESTAMP
        """, (user_id, first_name, username))

        cursor.execute("""
            INSERT OR IGNORE INTO settings
            (telegram_id)
            VALUES (?)
        """, (user_id,))

        cursor.execute("""
            INSERT OR IGNORE INTO analytics
            (telegram_id)
            VALUES (?)
        """, (user_id,))

        conn.commit()

    finally:
        conn.close()


# ==========================================
# SAVE OR UPDATE MEMORY (SINGLE VALUE)
# ==========================================

def save_or_update_memory(
    user_id,
    memory_type,
    memory_value
):
    if not memory_value or not str(memory_value).strip():
        return

    memory_value = str(memory_value).strip()
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM memories
            WHERE telegram_id = ?
            AND category = ?
        """, (user_id, memory_type))

        cursor.execute("""
            INSERT INTO memories
            (telegram_id, category, content)
            VALUES (?, ?, ?)
        """, (user_id, memory_type, memory_value))

        conn.commit()

    finally:
        conn.close()


# ==========================================
# SAVE UNIQUE MEMORY (MULTI VALUE)
# ==========================================

def save_unique_memory(user_id, memory_type, memory_value):
    if not memory_value or not str(memory_value).strip():
        return

    memory_value = str(memory_value).strip()
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 1
            FROM memories
            WHERE telegram_id = ?
            AND category = ?
            AND LOWER(content) = LOWER(?)
        """, (user_id, memory_type, memory_value))

        exists = cursor.fetchone()

        if not exists:
            cursor.execute("""
                INSERT INTO memories
                (telegram_id, category, content)
                VALUES (?, ?, ?)
            """, (user_id, memory_type, memory_value))

            conn.commit()

    finally:
        conn.close()


# ==========================================
# SAVE MEMORY (ROUTER)
# ==========================================

def save_memory(user_id, memory_type, memory_value):
    if memory_type in SINGLE_VALUE_TYPES:
        save_or_update_memory(user_id, memory_type, memory_value)
    else:
        save_unique_memory(user_id, memory_type, memory_value)


# ==========================================
# GET RECENT MEMORIES
# ==========================================

def get_memories(user_id, limit=20):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT category, content
            FROM memories
            WHERE telegram_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_id, limit))

        return cursor.fetchall()

    finally:
        conn.close()


# ==========================================
# GET ALL USER MEMORIES
# ==========================================

def get_user_memories(user_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT category, content
            FROM memories
            WHERE telegram_id = ?
            ORDER BY created_at ASC
        """, (user_id,))

        return cursor.fetchall()

    finally:
        conn.close()


# ==========================================
# DELETE USER DATA
# ==========================================

def delete_user_data(user_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        tables = [
            "memories",
            "settings",
            "profiles",
            "goals",
            "life_events",
            "relationships",
            "chat_history",
            "reports",
            "analytics"
        ]

        for table in tables:
            cursor.execute(
                f"DELETE FROM {table} WHERE telegram_id = ?",
                (user_id,)
            )

        cursor.execute("""
            DELETE FROM users
            WHERE telegram_id = ?
        """, (user_id,))

        conn.commit()

    finally:
        conn.close()


# ==========================================
# BUILD MEMORY CONTEXT
# ==========================================

def build_memory_context(user_id):
    memories = get_user_memories(user_id)

    grouped = defaultdict(list)

    for row in memories:
        memory_type = row["category"] if isinstance(row, dict) or hasattr(row, "keys") else row[0]
        memory_value = row["content"] if isinstance(row, dict) or hasattr(row, "keys") else row[1]
        grouped[memory_type].append(memory_value)

    context = "Known User Information:\n\n"

    # Single-value memories
    single_labels = {
        "name": "Name",
        "age": "Age",
        "city": "City",
        "profession": "Profession",
        "goal": "Goal"
    }

    for memory_type, label in single_labels.items():
        if grouped.get(memory_type):
            context += f"{label}: {grouped[memory_type][-1]}\n"

    # Multi-value memories
    multi_labels = {
        "interest": "Interests",
        "skill": "Skills",
        "favorite_subject": "Favorite Subjects",
        "hobby": "Hobbies",
        "favorite_movie": "Favorite Movies",
        "favorite_food": "Favorite Foods",
        "favorite_genre": "Favorite Genres"
    }

    for memory_type, label in multi_labels.items():
        if grouped.get(memory_type):
            context += f"\n{label}:\n"
            for item in grouped[memory_type]:
                context += f"- {item}\n"

    if not memories:
        context += "No saved memories yet."

    return context


# ==========================================
# MEMORY SETTINGS
# ==========================================

def set_memory_enabled(user_id, enabled):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        val = 1 if enabled else 0

        cursor.execute("""
            UPDATE users
            SET memory_enabled = ?
            WHERE telegram_id = ?
        """, (val, user_id))

        cursor.execute("""
            UPDATE settings
            SET memory_enabled = ?
            WHERE telegram_id = ?
        """, (val, user_id))

        conn.commit()

    finally:
        conn.close()


def get_memory_enabled(user_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT memory_enabled
            FROM users
            WHERE telegram_id = ?
        """, (user_id,))

        row = cursor.fetchone()

        return bool(row["memory_enabled"]) if row else True

    finally:
        conn.close()