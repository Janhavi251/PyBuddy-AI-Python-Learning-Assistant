"""
auth.py
-------
Purpose : Authentication logic for PyBuddy.
          Handles login, signup, logout, session restore, and password ops.
Connects : auth_ui.py and app.py call functions from here.
           database.py handles SQLite. session_store.py handles tokens.
"""

import re
import bcrypt
import streamlit as st

from database import create_user, get_user_by_email, get_user_stats, update_user_stats
from session_store import (
    create_session,
    get_session_email,
    delete_session,
    delete_all_sessions_for_email,
    save_token_to_state,
    get_token_from_state,
    clear_token_from_state,
)


# ─────────────────────────────────────────────────────────────────────────────
# PASSWORD UTILITIES
# ─────────────────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"), bcrypt.gensalt(rounds=12)
    ).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ─────────────────────────────────────────────────────────────────────────────
# VALIDATION
# ─────────────────────────────────────────────────────────────────────────────

def validate_email(email: str) -> bool:
    return bool(re.match(
        r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email.strip()
    ))


def validate_password(password: str) -> tuple:
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    return True, ""


def validate_name(name: str) -> tuple:
    name = name.strip()
    if len(name) < 2:
        return False, "Name must be at least 2 characters."
    return True, ""


# ─────────────────────────────────────────────────────────────────────────────
# SESSION POPULATION
# ─────────────────────────────────────────────────────────────────────────────

def _populate_session(user_row) -> None:
    """Load user info and stats from DB into st.session_state."""
    st.session_state["user_id"]    = user_row["id"]
    st.session_state["user_name"]  = user_row["name"]
    st.session_state["user_email"] = user_row["email"]

    stats = get_user_stats(user_row["id"])
    st.session_state["visited_topics"]  = stats.get("topics_visited", [])
    st.session_state["total_xp"]        = stats.get("total_xp", 0)
    st.session_state["quizzes_taken"]   = stats.get("quizzes_taken", 0)
    st.session_state["challenges_done"] = stats.get("challenges_done", 0)
    st.session_state["favorites"]       = stats.get("favorites", [])


# ─────────────────────────────────────────────────────────────────────────────
# AUTH FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def login(email: str, password: str, remember_me: bool = True) -> tuple:
    """
    Verify credentials, populate session, create persistent token.
    Returns (True, "") on success or (False, error_message) on failure.
    """
    if not email.strip() or not password.strip():
        return False, "Please enter both email and password."

    # Validate email format before hitting the database
    if not validate_email(email):
        return False, "❌ Please enter a valid email address."

    user = get_user_by_email(email)
    if not user:
        return False, "No account found with this email address."

    if not verify_password(password, user["password_hash"]):
        return False, "Incorrect password. Please try again."

    _populate_session(user)

    token = create_session(user["email"], remember_me)
    save_token_to_state(token)

    return True, ""


def logout() -> None:
    """Save stats, delete token, clear session state."""
    user_id = st.session_state.get("user_id")
    if user_id:
        update_user_stats(user_id, {
            "topics_visited":  st.session_state.get("visited_topics", []),
            "total_xp":        st.session_state.get("total_xp", 0),
            "quizzes_taken":   st.session_state.get("quizzes_taken", 0),
            "challenges_done": st.session_state.get("challenges_done", 0),
            "favorites":       st.session_state.get("favorites", []),
        })

    token = get_token_from_state()
    if token:
        delete_session(token)

    st.session_state.clear()


def signup(name: str, email: str, password: str, confirm_password: str) -> tuple:
    """
    Register a new user.
    Returns (True, "") on success or (False, error_message) on failure.
    """
    valid_name, name_err = validate_name(name)
    if not valid_name:
        return False, name_err

    if not validate_email(email):
        return False, "Please enter a valid email address."

    valid_pw, pw_err = validate_password(password)
    if not valid_pw:
        return False, pw_err

    if password != confirm_password:
        return False, "Passwords do not match."

    hashed  = hash_password(password)
    created = create_user(name, email, hashed)

    if not created:
        return False, "An account with this email already exists."

    return True, ""


def restore_session() -> bool:
    """
    Restore a persistent session from a stored token.
    Called on every page rerun to keep users logged in after refresh.
    Returns True if session was restored, False otherwise.
    """
    token = get_token_from_state()
    if not token:
        return False

    email = get_session_email(token)
    if not email:
        clear_token_from_state()
        return False

    user = get_user_by_email(email)
    if not user:
        clear_token_from_state()
        return False

    _populate_session(user)
    return True


def is_logged_in() -> bool:
    """Returns True if user_id is in session state."""
    return "user_id" in st.session_state


def get_current_user() -> dict | None:
    """Returns current user info dict or None if not logged in."""
    if not is_logged_in():
        return None
    return {
        "id":    st.session_state.get("user_id"),
        "name":  st.session_state.get("user_name", ""),
        "email": st.session_state.get("user_email", ""),
    }
