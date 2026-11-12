from telegram import Update
from telegram.ext import ContextTypes

from app.database.memories import (
    get_memory_enabled,
    set_memory_enabled,
    save_user
)


async def memory(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user = update.effective_user
    user_id = user.id

    save_user(
        user_id,
        user.first_name or "Unknown",
        user.username or "NoUsername"
    )

    enabled = get_memory_enabled(user_id)
    status = "Enabled ✅" if enabled else "Disabled ⏸️"
    toggle_hint = (
        "Use /memoryoff to pause memory saving."
        if enabled
        else "Use /memoryon to resume memory saving."
    )

    await update.message.reply_text(
        f"🧠 Memory Status\n\n"
        f"Current Status: {status}\n\n"
        f"Nova uses memory to naturally remember your goals, skills, and interests across chats.\n\n"
        f"💡 {toggle_hint}"
    )


async def memory_on(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user = update.effective_user
    user_id = user.id

    save_user(
        user_id,
        user.first_name or "Unknown",
        user.username or "NoUsername"
    )

    set_memory_enabled(
        user_id,
        True
    )

    await update.message.reply_text(
        "🧠 Memory Enabled ✅\n\n"
        "Nova can now remember helpful details you share to personalize conversations 💜"
    )


async def memory_off(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user = update.effective_user
    user_id = user.id

    save_user(
        user_id,
        user.first_name or "Unknown",
        user.username or "NoUsername"
    )

    set_memory_enabled(
        user_id,
        False
    )

    await update.message.reply_text(
        "🧠 Memory Disabled ⏸️\n\n"
        "Nova will no longer save new memories from your messages.\n"
        "Your existing memories remain stored (use /forgetme if you wish to delete them)."
    )