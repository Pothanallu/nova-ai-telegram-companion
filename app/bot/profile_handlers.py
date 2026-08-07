from telegram import Update
from telegram.ext import ContextTypes

from app.database.memory import (
    build_memory_context,
    get_memory_enabled
)


async def profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    memory_context = build_memory_context(
        user_id
    )

    memory_status = (
        "Enabled"
        if get_memory_enabled(user_id)
        else "Disabled"
    )

    text = (
        "👤 Nova Profile 💜\n\n"
        f"{memory_context}\n\n"
        f"🧠 Memory: {memory_status}"
    )

    await update.message.reply_text(text)