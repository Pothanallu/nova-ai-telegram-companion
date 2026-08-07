from telegram import Update
from telegram.ext import ContextTypes

from app.database.reports import save_report
from app.utils.logger import report_logger

async def report(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    username = (
        update.effective_user.username
        or "NoUsername"
    )

    args = context.args

    if not args:

        await update.message.reply_text(
            "Usage:\n/report <your feedback>"
        )

        return

    report_text = " ".join(args)

    save_report(
        user_id,
        report_text
    )

    report_logger.warning(
        f"REPORT | User=@{username} | ID={user_id} | {report_text}"
    )

    await update.message.reply_text(
        """
📝 Report Submitted

Thank you for helping improve Nova.

Your feedback has been recorded 💜
"""
    )