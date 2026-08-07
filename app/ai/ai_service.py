from groq import Groq
from dotenv import load_dotenv
import os

from app.personality.prompt import SYSTEM_PROMPT

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


async def generate_reply(
    user_message,
    memory_context="",
    conversation_context=""
):

    try:

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[

                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },

                {
                    "role": "system",
                    "content": f"""
Known User Information:

{memory_context}

Use this information when answering questions about the user.
"""
                },

                {
                    "role": "system",
                    "content": f"""
Recent Conversation:

{conversation_context}

Use this conversation history to maintain continuity and remember recent topics.
"""
                },

                {
                    "role": "user",
                    "content": user_message
                }

            ],

            temperature=0.7,

            max_tokens=300

        )

        return response.choices[0].message.content

    except Exception as e:

        print("Groq Error:", e)

        return (
            "⚠️ Nova is having a little trouble right now.\n\n"
            "Please try again in a few moments 💜"
        )