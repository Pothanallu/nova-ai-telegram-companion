from telegram.constants import ChatMemberStatus

CHANNEL_USERNAME = "@NovaAICommunity"


async def is_member(bot, user_id):

    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_USERNAME,
            user_id=user_id
        )

        return member.status in [
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER
        ]

    except Exception as e:
        print("Membership Check Error:", e)
        return False