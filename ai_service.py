"""
ai_service.py
-------------
Purpose : Handles all AI API communication for pyBuddy.
          Uses Groq's ultra-fast inference API via the OpenAI-compatible
          client. Groq is free and responds in under 2 seconds.
          This is the ONLY file that talks to the AI backend.
          All other files (ui.py, prompts.py) stay clean.
Connects : ui.py calls generate_response(prompt).
           config.py provides the API key, base URL, and model name.
"""

from openai import OpenAI
from config import GROQ_API_KEY, GROQ_BASE_URL, AI_MODEL


def _create_client() -> OpenAI:
    """
    Creates an OpenAI-compatible client pointed at Groq's API.

    Why this function exists:
        Client creation is separated so it's easy to test and swap backends.
        Done once at module load — efficient across Streamlit reruns.

    Raises:
        ValueError : If GROQ_API_KEY is missing from the .env file.
    """
    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Please add it to your .env file: GROQ_API_KEY=gsk_..."
        )

    return OpenAI(
        api_key=GROQ_API_KEY,
        base_url=GROQ_BASE_URL,
    )


def generate_response(prompt: str) -> str:
    """
    Sends a prompt to Groq and returns the AI text response.

    Why this function exists:
        Single public function used by ui.py.
        All error handling is centralized here — the UI never crashes.

    Args:
        prompt : The complete prompt string built by prompts.py.

    Returns:
        The AI-generated text as a string, or a user-friendly error message.
    """
    try:
        response = _client.chat.completions.create(
            model=AI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are pyBuddy, a friendly Python tutor for beginners. "
                        "Always use clear markdown formatting in your responses."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.7,
            max_tokens=1500,
        )
        return response.choices[0].message.content

    except Exception as error:
        error_str = str(error).lower()

        # Detect specific error types and give friendly messages
        if "401" in error_str or "authentication" in error_str or "api key" in error_str:
            reason = "❌ Invalid API Key — please check your `.env` file."
        elif "429" in error_str or "rate" in error_str or "quota" in error_str:
            reason = "⏳ Free API limit reached — please wait a moment and try again."
        elif "timeout" in error_str or "timed out" in error_str:
            reason = "🌐 Request timed out — your internet may be slow."
        elif "connection" in error_str or "network" in error_str:
            reason = "🌐 Network error — please check your internet connection."
        else:
            reason = f"🔧 Unexpected error: `{str(error)}`"

        return (
            "## ⚠️ Unable to Contact AI\n\n"
            f"{reason}\n\n"
            "**Possible reasons:**\n"
            "- 🌐 Internet connection issue\n"
            "- 🔑 Invalid or expired API key\n"
            "- ⏱️ Free API rate limit reached\n"
            "- 🔧 Temporary server issue\n\n"
            "**What to do:**\n"
            "1. Check your internet connection\n"
            "2. Wait a few seconds and click Generate again\n"
            "3. Verify your `GROQ_API_KEY` in the `.env` file\n"
        )


# ── Module-level initialization ───────────────────────────────────────────────
# Client created once when this file is first imported.
_client: OpenAI = _create_client()
