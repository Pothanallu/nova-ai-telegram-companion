import os
from telegram.constants import ChatMemberStatus

CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "@NovaAICommunity")


async def is_member(bot, user_id) -> bool:
    if not CHANNEL_USERNAME:
        return True

    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_USERNAME,
            user_id=user_id
        )

        if member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER
        ):
            return True

        # Handle restricted members who are still inside the channel
        if (
            member.status == ChatMemberStatus.RESTRICTED
            and getattr(member, "is_member", False)
        ):
            return True

        return False

    except Exception as e:
        print("Membership Check Error:", e)
        return False