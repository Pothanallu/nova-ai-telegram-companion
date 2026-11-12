from collections import defaultdict
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import ContextTypes

from app.database.memories import (
    delete_user_data,
    get_user_memories
)


CATEGORY_LABELS = {
    "name": "Name",
    "age": "Age",
    "city": "City",
    "profession": "Profession",
    "company": "Company",
    "education_status": "Education Status",
    "field_of_study": "Field of Study",
    "college_year": "College Year",
    "goal": "Goal",
    "preparing_for": "Preparing For",
    "skill": "Skills",
    "favorite_subject": "Favorite Subjects",
    "interest": "Interests",
    "hobby": "Hobbies",
    "favorite_movie": "Favorite Movies",
    "favorite_food": "Favorite Foods",
    "favorite_genre": "Favorite Genres"
}


# ==========================
# /privacy
# ==========================

async def privacy(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message:
        return

    await update.message.reply_text(
        "🔒 Nova Privacy Policy 💜\n\n"
        "- Your conversations are private and not shared with others.\n"
        "- Only helpful context you share is stored to personalize your experience.\n"
        "- You can view your stored information anytime using /mydata.\n"
        "- You can pause or resume memory anytime with /memoryoff and /memoryon.\n"
        "- You can permanently delete all stored data using /forgetme.\n\n"
        "🤖 About Nova\n\n"
        "- Nova is an AI companion, not a human.\n"
        "- Nova does not sell or share your personal information.\n"
        "- Nova is designed to be supportive, respectful, and privacy-conscious.\n\n"
        "⚠️ Important\n"
        "Once your data is deleted using /forgetme, it cannot be recovered."
    )


# ==========================
# /mydata
# ==========================

async def my_data(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user_id = update.effective_user.id
    memories = get_user_memories(user_id)

    if not memories:
        await update.message.reply_text(
            "🗂️ No stored data found yet.\n\n"
            "As we chat, any helpful details you share (like your goals, skills, or interests) will appear here 💜"
        )
        return

    grouped = defaultdict(list)
    for row in memories:
        memory_type = row["category"] if isinstance(row, dict) or hasattr(row, "keys") else row[0]
        memory_value = row["content"] if isinstance(row, dict) or hasattr(row, "keys") else row[1]
        if memory_value not in grouped[memory_type]:
            grouped[memory_type].append(memory_value)

    lines = ["🗂️ Stored Information\n"]

    # Display known categories in clean order first
    for key, label in CATEGORY_LABELS.items():
        if grouped.get(key):
            values_str = ", ".join(grouped.pop(key))
            lines.append(f"• {label}: {values_str}")

    # Display any other custom categories
    for key, values in grouped.items():
        label = key.replace("_", " ").title()
        values_str = ", ".join(values)
        lines.append(f"• {label}: {values_str}")

    lines.append("\n💡 Use /forgetme anytime to clear your stored data.")

    await update.message.reply_text("\n".join(lines))


# ==========================
# /forgetme
# ==========================

async def forget_me(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message:
        return

    keyboard = [
        [
            InlineKeyboardButton(
                "✅ Delete My Data",
                callback_data="confirm_delete"
            )
        ],
        [
            InlineKeyboardButton(
                "❌ Cancel",
                callback_data="cancel_delete"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "⚠️ Delete Stored Data\n\n"
        "This will permanently delete all your stored memories, chat history, and profile information.\n\n"
        "Examples:\n"
        "- Name & Profile\n"
        "- Goals & Preparation\n"
        "- Interests & Skills\n"
        "- Recent Chat Continuity\n\n"
        "🚨 Important:\n"
        "Once deleted, your data cannot be recovered.\n\n"
        "Are you sure you want to continue?",
        reply_markup=reply_markup
    )


# ==========================
# Callback Button Handler
# ==========================

async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    if not query:
        return

    await query.answer()

    user_id = query.from_user.id

    if query.data == "confirm_delete":
        delete_user_data(user_id)

        await query.edit_message_text(
            "✅ Data Deleted\n\n"
            "All stored memories, chat history, and profile information have been permanently deleted.\n\n"
            "Nova will start fresh the next time you chat 💜"
        )

    elif query.data == "cancel_delete":
        await query.edit_message_text(
            "❌ Data deletion cancelled. Your memories are safe 💜"
        )