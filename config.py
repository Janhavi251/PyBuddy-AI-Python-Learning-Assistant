"""
config.py
---------
Purpose : Central configuration file for pyBuddy.
          Loads environment variables and defines all app-wide constants.
          Every other module imports from here — no hardcoding elsewhere.
Connects : app.py, ui.py, prompts.py, gemini_service.py
"""

import os
import streamlit as st
from dotenv import load_dotenv

# Load .env file for local development
load_dotenv()

# ── Groq API ──────────────────────────────────────────────────────────────────
# On Streamlit Cloud: reads from st.secrets
# On local machine:   reads from .env file
def _get_secret(key: str) -> str:
    try:
        return st.secrets[key]
    except Exception:
        return os.getenv(key, "")

GROQ_API_KEY: str  = _get_secret("GROQ_API_KEY")
GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

# ── AI Model ──────────────────────────────────────────────────────────────────
# Llama 3.3 70B on Groq — very fast and highly capable
AI_MODEL: str = "llama-3.3-70b-versatile"

# ── App Metadata ──────────────────────────────────────────────────────────────
APP_TITLE: str     = "🐍 PyBuddy"
APP_SUBTITLE: str  = "Your AI Python Learning Assistant"
APP_NAME: str      = "🐍 PyBuddy"
APP_DEVELOPER: str = "Janhavi Rajput"
APP_VERSION: str   = "1.0"
APP_FRAMEWORK: str = "Streamlit"
APP_AI_MODEL: str  = "Groq · Llama 3.3 70B"
APP_PURPOSE: str   = "Python Learning Assistant"

# ── Learning Topics ───────────────────────────────────────────────────────────
TOPICS: list[str] = [
    "Variables",
    "Data Types",
    "Operators",
    "Input & Output",
    "Conditional Statements",
    "Loops",
    "Functions",
    "Lists",
    "Tuples",
    "Dictionaries",
    "Sets",
    "OOP Basics",
]

# ── Activities ────────────────────────────────────────────────────────────────
ACTIVITIES: list[str] = [
    "Explain Concept",          # ✅ Implemented
    "Real-Life Example",        # ✅ Implemented
    "Code Example",             # ✅ Implemented
    "Practice Question",        # ✅ Implemented
    "Generate Quiz",            # ✅ Implemented
    "Evaluate My Answer",       # ✅ Implemented
    "Common Mistakes",          # ✅ Implemented
    "Interview Questions",      # ✅ Implemented
    "Mini Coding Challenge",    # ✅ Implemented
    "AI Feedback Report",       # ✅ Implemented
    "Visual Learning",          # ✅ Implemented
    "Ask Anything",             # ✅ Implemented
]

# Activities fully implemented — used to guard unimplemented ones in the UI
IMPLEMENTED_ACTIVITIES: list[str] = [
    "Explain Concept",
    "Real-Life Example",
    "Code Example",
    "Practice Question",
    "Generate Quiz",
    "Evaluate My Answer",
    "Common Mistakes",
    "Interview Questions",
    "Mini Coding Challenge",
    "AI Feedback Report",
    "Visual Learning",
    "Ask Anything",
]
INPUT_ACTIVITIES: list[str] = [
    "Evaluate My Answer",
    "AI Feedback Report",
    "Ask Anything",
]

# XP reward per challenge difficulty
XP_REWARDS: dict[str, int] = {
    "Beginner":     10,
    "Intermediate": 20,
    "Advanced":     30,
}

# ── Difficulty Levels ─────────────────────────────────────────────────────────
DIFFICULTY_LEVELS: list[str] = ["Beginner", "Intermediate", "Advanced"]

# ── Total topic count — used for progress calculation ─────────────────────────
TOTAL_TOPICS: int = 12
