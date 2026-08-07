from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import ContextTypes

from app.ai.ai_service import generate_reply
from app.ai.memory_extractor import extract_memories

from app.utils.channel_check import is_member
from app.utils.logger import (
    logger,
    error_logger
)
from app.database.memory import (
    save_memory,
    build_memory_context
)

from app.database.chat_history import (
    save_chat_message,
    get_recent_messages
)

from app.database.memory import get_memory_enabled

from app.database.users import (
    create_user_if_not_exists
)

# ==========================
# /start
# ==========================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    welcome_message = """
Hi, I'm Nova ✨

Your AI companion for meaningful conversations, motivation, learning, support, and fun chats.

To chat with Nova, please join our community channel first 💜
"""

    keyboard = [
        [
            InlineKeyboardButton(
                "📢 Join Nova AI Community",
                url="https://t.me/NovaAICommunity"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(
        keyboard
    )

    await update.message.reply_text(
        welcome_message,
        reply_markup=reply_markup
    )


# ==========================
# Chat Messages
# ==========================

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    # Ignore non-message updates
    if not update:
        return

    if not update.effective_user:
        return

    if not update.message:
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

            keyboard = [
                [
                    InlineKeyboardButton(
                        "📢 Join Nova AI Community",
                        url="https://t.me/NovaAICommunity"
                    )
                ]
            ]

            reply_markup = InlineKeyboardMarkup(
                keyboard
            )

            await update.message.reply_text(
                "🔒 Nova AI is available only for members of our community.\n\n"
                "Please join the Nova AI Community first and then send your message again.",
                reply_markup=reply_markup
            )

            return

        # ==========================
        # User Message
        # ==========================

        user_message = update.message.text or ""

        if not user_message.strip():
            return

        # ==========================
        # Load Conversation History
        # ==========================

        recent_messages = get_recent_messages(
            user_id,
            limit=10
        )

        conversation_context = ""

        for role, message in recent_messages:

            conversation_context += (
                f"{role}: {message}\n"
            )

        # ==========================
        # Extract Memories
        # ==========================

        if get_memory_enabled(user_id):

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

        # ==========================
        # Typing Indicator
        # ==========================

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )

        # ==========================
        # Build Memory Context
        # ==========================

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

        await update.message.reply_text(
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