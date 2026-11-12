from collections import defaultdict
from telegram import Update
from telegram.ext import ContextTypes

from app.database.memories import (
    get_user_memories,
    get_memory_enabled
)


SINGLE_PROFILE_FIELDS = [
    ("name", "Name"),
    ("age", "Age"),
    ("city", "City"),
    ("education_status", "Status"),
    ("field_of_study", "Field of Study"),
    ("college_year", "College Year"),
    ("profession", "Profession"),
    ("company", "Company"),
    ("goal", "Current Goal"),
    ("preparing_for", "Preparing For")
]

MULTI_PROFILE_FIELDS = [
    ("skill", "Skills"),
    ("favorite_subject", "Favorite Subjects"),
    ("interest", "Interests"),
    ("hobby", "Hobbies"),
    ("favorite_movie", "Favorite Movies"),
    ("favorite_food", "Favorite Foods"),
    ("favorite_genre", "Favorite Genres")
]


async def profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user = update.effective_user
    user_id = user.id
    fallback_name = user.first_name or "Friend"

    memories = get_user_memories(user_id)
    grouped = defaultdict(list)

    for row in memories:
        memory_type = row["category"] if isinstance(row, dict) or hasattr(row, "keys") else row[0]
        memory_value = row["content"] if isinstance(row, dict) or hasattr(row, "keys") else row[1]
        if memory_value not in grouped[memory_type]:
            grouped[memory_type].append(memory_value)

    lines = ["👤 Nova User Profile 💜\n"]

    if not grouped.get("name"):
        lines.append(f"• Name: {fallback_name}")

    for key, label in SINGLE_PROFILE_FIELDS:
        if grouped.get(key):
            lines.append(f"• {label}: {grouped[key][-1]}")

    for key, label in MULTI_PROFILE_FIELDS:
        if grouped.get(key):
            items_str = ", ".join(grouped[key])
            lines.append(f"• {label}: {items_str}")

    if not memories:
        lines.append("\nNo personal details saved yet. Chat with Nova to build your profile!")

    memory_enabled = get_memory_enabled(user_id)
    memory_status = "Enabled ✅" if memory_enabled else "Disabled ⏸️"

    lines.append(f"\n🧠 Memory Status: {memory_status}")

    await update.message.reply_text("\n".join(lines))