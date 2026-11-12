from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)
from telegram import BotCommand
from dotenv import load_dotenv
import os

from app.bot.handlers import (
    start,
    handle_message
)
from app.bot.privacy_handlers import (
    privacy,
    my_data,
    forget_me,
    button_handler
)
from app.bot.profile_handlers import (
    profile
)
from app.bot.report_handlers import (
    report
)
from app.bot.memory_handlers import (
    memory,
    memory_on,
    memory_off
)
from app.database.db import init_db
from app.utils.logger import (
    logger,
    error_logger
)

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


# ==========================
# Telegram Commands
# ==========================

async def set_commands(application):
    commands = [
        BotCommand(
            "start",
            "Start Nova"
        ),
        BotCommand(
            "profile",
            "View your Nova profile"
        ),
        BotCommand(
            "memory",
            "View memory status"
        ),
        BotCommand(
            "memoryon",
            "Enable memory"
        ),
        BotCommand(
            "memoryoff",
            "Disable memory"
        ),
        BotCommand(
            "mydata",
            "View stored memories"
        ),
        BotCommand(
            "privacy",
            "View privacy policy"
        ),
        BotCommand(
            "forgetme",
            "Delete all stored data"
        ),
        BotCommand(
            "report",
            "Report a bug or send feedback"
        )
    ]

    await application.bot.set_my_commands(
        commands
    )


# ==========================
# Startup Hook
# ==========================

async def post_init(application):
    await set_commands(
        application
    )


# ==========================
# Global Error Handler
# ==========================

async def global_error_handler(update, context):
    error_logger.error(
        f"Unhandled Update Error: {context.error}",
        exc_info=context.error
    )


# ==========================
# Main
# ==========================

def main():
    if not BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN is missing from environment variables.")

    # Initialize Database
    init_db()

    logger.info(
        "Database Initialized"
    )

    # Create Application
    app = (
        Application
        .builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    # ==========================
    # Commands
    # ==========================

    app.add_handler(
        CommandHandler(
            "start",
            start
        )
    )

    app.add_handler(
        CommandHandler(
            "profile",
            profile
        )
    )

    app.add_handler(
        CommandHandler(
            "memory",
            memory
        )
    )

    app.add_handler(
        CommandHandler(
            "memoryon",
            memory_on
        )
    )

    app.add_handler(
        CommandHandler(
            "memoryoff",
            memory_off
        )
    )

    app.add_handler(
        CommandHandler(
            "mydata",
            my_data
        )
    )

    app.add_handler(
        CommandHandler(
            "privacy",
            privacy
        )
    )

    app.add_handler(
        CommandHandler(
            "forgetme",
            forget_me
        )
    )

    app.add_handler(
        CommandHandler(
            "report",
            report
        )
    )

    # ==========================
    # Button Callbacks
    # ==========================

    app.add_handler(
        CallbackQueryHandler(
            button_handler
        )
    )

    # ==========================
    # Messages
    # ==========================

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    # ==========================
    # Error Handler
    # ==========================

    app.add_error_handler(
        global_error_handler
    )

    logger.info(
        "Nova AI Started Successfully"
    )

    print(
        "Nova AI is running..."
    )

    app.run_polling(
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()