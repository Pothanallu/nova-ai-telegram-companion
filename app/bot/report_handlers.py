from telegram import Update
from telegram.ext import ContextTypes

from app.database.memories import save_user
from app.database.reports import save_report
from app.utils.logger import report_logger


async def report(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update or not update.message or not update.effective_user:
        return

    user = update.effective_user
    user_id = user.id
    username = user.username or "NoUsername"
    first_name = user.first_name or "Unknown"

    # Ensure user exists in 'users' table before inserting into 'reports' (foreign key safety)
    save_user(
        user_id,
        first_name,
        username
    )

    args = context.args

    if not args:
        await update.message.reply_text(
            "📝 Send Feedback or Report an Issue\n\n"
            "Usage:\n"
            "/report <your feedback or bug report>\n\n"
            "Example:\n"
            "/report I love the new memory feature!"
        )
        return

    report_text = " ".join(args).strip()

    if not report_text:
        return

    save_report(
        user_id,
        report_text
    )

    report_logger.warning(
        f"REPORT | User=@{username} | ID={user_id} | {report_text}"
    )

    await update.message.reply_text(
        "📝 Report Submitted ✅\n\n"
        "Thank you for helping improve Nova.\n"
        "Your feedback has been recorded 💜"
    )