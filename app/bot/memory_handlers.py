from telegram import Update
from telegram.ext import ContextTypes

from app.database.memory import (
    get_memory_enabled,
    set_memory_enabled
)


async def memory(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    status = (
        "Enabled"
        if get_memory_enabled(user_id)
        else "Disabled"
    )

    await update.message.reply_text(
        f"""
🧠 Memory Status

Current Status: {status}

Nova uses memory to remember goals, interests, and preferences.
"""
    )


async def memory_on(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    set_memory_enabled(
        user_id,
        True
    )

    await update.message.reply_text(
        """
🧠 Memory Enabled

Nova can now remember new information to personalize conversations 💜
"""
    )


async def memory_off(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    set_memory_enabled(
        user_id,
        False
    )

    await update.message.reply_text(
        """
🧠 Memory Disabled

Nova will no longer save new memories.

Existing memories remain stored.
"""
    )