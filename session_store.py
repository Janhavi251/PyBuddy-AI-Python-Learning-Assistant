"""
session_store.py
----------------
Purpose : Persistent session storage for PyBuddy.
          Stores signed session tokens in a local JSON file so users
          stay logged in across browser refreshes and Streamlit reruns.

How it works:
    1. On login, generate a secure random token and store it in sessions.json
       along with the user's email, expiry timestamp, and remember_me flag.
    2. On every app start, read the token from st.query_params or a local
       session file and look it up in sessions.json.
    3. On logout, delete the token from sessions.json.

Security:
    - Tokens are 32-byte cryptographically random hex strings.
    - Passwords are NEVER stored — only the email and token.
    - Tokens expire after 30 days (remember_me=True) or 8 hours (False).
    - Expired tokens are purged automatically on every read.

Connects : auth.py (AuthManager) calls this module exclusively.
"""

import os
import json
import secrets
import streamlit as st
from datetime import datetime, timedelta

# Path to the session store file
_STORE_PATH = os.path.join(os.path.dirname(__file__), ".session_store.json")

# Session durations
_REMEMBER_DURATION  = timedelta(days=30)
_SESSION_DURATION   = timedelta(hours=8)

# Streamlit query param key used to pass token in URL
_TOKEN_PARAM = "sid"


# ─────────────────────────────────────────────────────────────────────────────
# INTERNAL HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _load_store() -> dict:
    """Reads the session store from disk. Returns empty dict on error."""
    try:
        if os.path.exists(_STORE_PATH):
            with open(_STORE_PATH, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _save_store(store: dict) -> None:
    """Writes the session store to disk."""
    try:
        with open(_STORE_PATH, "w") as f:
            json.dump(store, f, indent=2)
    except Exception:
        pass


def _purge_expired(store: dict) -> dict:
    """Removes expired tokens from the store and returns the cleaned dict."""
    now = datetime.utcnow()
    valid = {}
    for token, data in store.items():
        try:
            expiry = datetime.fromisoformat(data["expires_at"])
            if expiry > now:
                valid[token] = data
        except Exception:
            pass
    return valid


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC API
# ─────────────────────────────────────────────────────────────────────────────

def create_session(email: str, remember_me: bool = True) -> str:
    """
    Creates a new persistent session token for the given email.

    Args:
        email       : The authenticated user's email (lowercase).
        remember_me : If True, session lasts 30 days. Otherwise 8 hours.

    Returns:
        The generated session token string.
    """
    token    = secrets.token_hex(32)
    duration = _REMEMBER_DURATION if remember_me else _SESSION_DURATION
    expires  = (datetime.utcnow() + duration).isoformat()

    store = _load_store()
    store = _purge_expired(store)
    store[token] = {
        "email":      email.strip().lower(),
        "expires_at": expires,
        "remember":   remember_me,
        "created_at": datetime.utcnow().isoformat(),
    }
    _save_store(store)
    return token


def get_session_email(token: str) -> str | None:
    """
    Looks up a token and returns the associated email if valid and not expired.

    Returns:
        Email string if valid, None otherwise.
    """
    if not token:
        return None

    store = _load_store()
    store = _purge_expired(store)
    _save_store(store)  # Persist purge

    data = store.get(token)
    if not data:
        return None

    return data.get("email")


def delete_session(token: str) -> None:
    """Removes a session token from the store (logout)."""
    store = _load_store()
    store.pop(token, None)
    _save_store(store)


def delete_all_sessions_for_email(email: str) -> None:
    """Removes ALL sessions for a given email (e.g., password reset)."""
    store   = _load_store()
    cleaned = {t: d for t, d in store.items()
               if d.get("email") != email.strip().lower()}
    _save_store(cleaned)


# ─────────────────────────────────────────────────────────────────────────────
# STREAMLIT SESSION STATE HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def save_token_to_state(token: str) -> None:
    """Saves the session token in Streamlit session state for this browser tab."""
    st.session_state["_session_token"] = token


def get_token_from_state() -> str:
    """Gets the current session token from Streamlit session state."""
    return st.session_state.get("_session_token", "")


def clear_token_from_state() -> None:
    """Removes the session token from Streamlit session state."""
    st.session_state.pop("_session_token", None)
