from groq import AsyncGroq
from dotenv import load_dotenv
import os

from app.personality.prompt import SYSTEM_PROMPT

load_dotenv()

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY")
)

DEFAULT_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


async def generate_reply(
    user_message,
    memory_context="",
    conversation_context=""
):
    try:
        system_content = SYSTEM_PROMPT

        if memory_context and "No saved memories yet." not in memory_context:
            system_content += (
                f"\n\n# Background User Context (Use silently; only mention if relevant)\n"
                f"{memory_context}"
            )

        if conversation_context:
            system_content += (
                f"\n\n# Recent Chat History (For continuity)\n"
                f"{conversation_context}"
            )

        response = await client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_content
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.65,
            max_tokens=800
        )

        reply = response.choices[0].message.content
        return reply.strip() if reply else "Got it 💜"

    except Exception as e:
        print("Groq Error:", e)
        return (
            "⚠️ Nova is having a little trouble right now.\n\n"
            "Please try again in a few moments 💜"
        )