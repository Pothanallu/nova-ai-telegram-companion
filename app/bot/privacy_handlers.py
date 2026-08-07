from telegram import Update
from telegram.ext import ContextTypes

from app.database.memory import delete_user_data

from app.database.memory import get_user_memories

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import ContextTypes

from telegram.ext import CallbackContext
from telegram import Update

from app.database.memory import delete_user_data

async def privacy(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
    """
🔒 Nova Privacy Policy 💜

• Your conversations are not shared with others.
• Only necessary information is stored to improve your experience.
• Memory helps Nova personalize conversations and remember important details.
• You can view your stored information anytime using /mydata.
• You can permanently delete your stored data using /forgetme.

🤖 About Nova

• Nova is an AI companion, not a human.
• Nova does not sell your personal information.
• Nova is designed to be helpful, respectful, and privacy-conscious.

⚠️ Important

Once your data is deleted using /forgetme, it cannot be recovered.
"""
)

async def forget_me(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    delete_user_data(user_id)

    await update.message.reply_text(
        "Your stored data has been deleted successfully 💜"
    )

async def my_data(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    memories = get_user_memories(user_id)

    if not memories:

        await update.message.reply_text(
            "No stored data found."
        )

        return

    text = "Stored Information\n\n"

    for memory_type, memory_value in memories:

        text += f"{memory_type}: {memory_value}\n"

    await update.message.reply_text(text)

async def forget_me(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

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
        """
⚠️ Delete Stored Data

This will permanently delete all your stored memories and profile information.

Examples:
• Name
• Goals
• Interests
• Skills
• Preferences

🚨 Important:
Once deleted, your data cannot be recovered.

Are you sure you want to continue?
""",
        reply_markup=reply_markup
    )

async def button_handler(
    update: Update,
    context: CallbackContext
):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    if query.data == "confirm_delete":

        delete_user_data(user_id)

        await query.edit_message_text(
            """
✅ Data Deleted

All stored memories and profile information have been permanently deleted.

Nova will start fresh the next time you chat.

⚠️ Deleted data cannot be recovered.
"""
        )

    elif query.data == "cancel_delete":

        await query.edit_message_text(
            "❌ Data deletion cancelled."
        )
