from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from app.ai.ai_service import generate_reply
from app.ai.memory_extractor import extract_memories

from app.utils.channel_check import is_member
from app.utils.logger import (
    logger,
    error_logger
)
from app.database.memories import (
    save_memory,
    build_memory_context,
    get_memory_enabled
)
from app.database.chat_history import (
    save_chat_message,
    get_recent_messages
)
from app.database.users import (
    create_user_if_not_exists,
    update_last_seen
)


COMMUNITY_URL = "https://t.me/NovaAICommunity"


def get_community_keyboard():
    keyboard = [
        [
            InlineKeyboardButton(
                "📢 Join Nova AI Community",
                url=COMMUNITY_URL
            )
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


async def send_formatted_reply(message_obj, text: str):
    """Sends reply with Markdown formatting, falling back safely to plain text."""
    try:
        await message_obj.reply_text(
            text,
            parse_mode=ParseMode.MARKDOWN
        )
    except Exception:
        await message_obj.reply_text(text)


# ==========================
# /start
# ==========================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user = update.effective_user
    user_id = user.id
    username = user.username or "NoUsername"
    first_name = user.first_name or "Friend"

    create_user_if_not_exists(
        user_id,
        first_name,
        username
    )
    update_last_seen(user_id)

    joined = await is_member(
        context.bot,
        user_id
    )

    if not joined:
        welcome_message = (
            f"Hi {first_name}, I'm Nova ✨\n\n"
            "Your AI companion for meaningful conversations, motivation, "
            "learning, support, and fun chats.\n\n"
            "To start chatting with me, please join our community channel first 💜"
        )
        await update.message.reply_text(
            welcome_message,
            reply_markup=get_community_keyboard()
        )
        return

    welcome_back_message = (
        f"Hey {first_name}, I'm Nova ✨\n\n"
        "I'm here whenever you want to chat, talk through something on your mind, "
        "or work through a study topic together.\n\n"
        "What's on your mind today?"
    )
    await update.message.reply_text(welcome_back_message)


# ==========================
# Chat Messages
# ==========================

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    # Ignore non-message updates
    if not update or not update.effective_user or not update.message:
        return

    try:
        user = update.effective_user

        user_id = user.id
        username = user.username or "NoUsername"
        first_name = user.first_name or "Unknown"

        create_user_if_not_exists(
            user_id,
            first_name,
            username
        )

        update_last_seen(
            user_id
        )

        logger.info(
            f"Message Received | ID={user_id} | Name={first_name} | Username=@{username}"
        )

        # ==========================
        # Channel Membership Check
        # ==========================

        joined = await is_member(
            context.bot,
            user_id
        )

        if not joined:
            logger.warning(
                f"Access Denied | ID={user_id}"
            )

            await update.message.reply_text(
                "🔒 Nova AI is available only for members of our community.\n\n"
                "Please join the Nova AI Community first and then send your message again.",
                reply_markup=get_community_keyboard()
            )
            return

        # ==========================
        # User Message
        # ==========================

        user_message = (update.message.text or "").strip()

        if not user_message:
            return

        # ==========================
        # Typing Indicator
        # ==========================

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )

        # ==========================
        # Load Conversation History
        # ==========================

        recent_messages = get_recent_messages(
            user_id,
            limit=10
        )

        conversation_lines = []
        for row in recent_messages:
            role = row["role"] if isinstance(row, dict) or hasattr(row, "keys") else row[0]
            msg = row["message"] if isinstance(row, dict) or hasattr(row, "keys") else row[1]
            speaker = "User" if role == "user" else "Nova"
            conversation_lines.append(f"{speaker}: {msg}")

        conversation_context = "\n".join(conversation_lines)

        # ==========================
        # Extract & Build Memories
        # ==========================

        memory_enabled = get_memory_enabled(user_id)
        memory_context = ""

        if memory_enabled:
            memories = extract_memories(
                user_message
            )

            for memory_type, memory_value in memories:
                save_memory(
                    user_id,
                    memory_type,
                    memory_value
                )
                logger.info(
                    f"Memory Saved | {memory_type}: {memory_value}"
                )

            memory_context = build_memory_context(
                user_id
            )

        # ==========================
        # Generate Nova Reply
        # ==========================

        ai_reply = await generate_reply(
            user_message,
            memory_context,
            conversation_context
        )

        if not ai_reply:
            logger.warning(
                f"Empty AI Response | User=@{username}"
            )
            ai_reply = (
                "⚠️ Nova couldn't generate a response right now.\n\n"
                "Please try again in a moment 💜"
            )

        # ==========================
        # Send Reply
        # ==========================

        await send_formatted_reply(
            update.message,
            ai_reply
        )

        logger.info(
            f"Nova Reply Sent | User=@{username}"
        )

        # ==========================
        # Save Chat History
        # ==========================

        save_chat_message(
            user_id,
            "user",
            user_message
        )

        save_chat_message(
            user_id,
            "assistant",
            ai_reply
        )

    except Exception as e:
        error_logger.error(
            f"Nova Error | {str(e)}",
            exc_info=True
        )
        logger.error(
            f"Nova Error | {str(e)}"
        )

        if update and update.message:
            await update.message.reply_text(
                "⚠️ Nova is having a little trouble right now.\n\n"
                "Please try again in a few moments 💜"
            )