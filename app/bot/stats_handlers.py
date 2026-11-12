from telegram import Update
from telegram.ext import ContextTypes

from app.database.memories import get_user_memories
from app.database.chat_history import get_recent_messages

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    memories = get_user_memories(user_id)
    messages = get_recent_messages(user_id, limit=100000)

    await update.message.reply_text(
        f"""
📊 Nova Statistics

🧠 Memories Stored: {len(memories)}
💬 Messages Recorded: {len(messages)}

Thank you for being part of Nova 💜
"""
    )