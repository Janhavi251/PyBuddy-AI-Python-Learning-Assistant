"""
database.py
-----------
Purpose : All SQLite database operations for PyBuddy authentication.
          Creates and manages the users table and user_stats table.
          No UI code lives here — pure data layer.
Connects : auth.py calls functions from here.
"""

import sqlite3
import os
import json
from datetime import datetime

# Database file stored in the project folder
DB_PATH = os.path.join(os.path.dirname(__file__), "pybuddy.db")


def get_connection() -> sqlite3.Connection:
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


def init_db() -> None:
    """
    Creates all required tables on first run.
    Safe to call multiple times — uses IF NOT EXISTS.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ── Users table ───────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            email         TEXT    NOT NULL UNIQUE,
            password_hash TEXT    NOT NULL,
            created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)

    # ── User stats table ──────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_stats (
            user_id          INTEGER PRIMARY KEY,
            topics_visited   TEXT    NOT NULL DEFAULT '',
            total_xp         INTEGER NOT NULL DEFAULT 0,
            quizzes_taken    INTEGER NOT NULL DEFAULT 0,
            challenges_done  INTEGER NOT NULL DEFAULT 0,
            favorites        TEXT    NOT NULL DEFAULT '',
            quiz_scores      TEXT    NOT NULL DEFAULT '{}',
            last_active      TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────────────────────────
# USER OPERATIONS
# ─────────────────────────────────────────────────────────────────────────────

def create_user(name: str, email: str, password_hash: str) -> bool:
    """
    Inserts a new user into the database.

    Returns:
        True if created successfully, False if email already exists.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (name.strip(), email.strip().lower(), password_hash, datetime.now().isoformat()),
        )
        user_id = cursor.lastrowid

        # Create empty stats row for the new user
        cursor.execute(
            "INSERT INTO user_stats (user_id) VALUES (?)",
            (user_id,),
        )

        conn.commit()
        conn.close()
        return True

    except sqlite3.IntegrityError:
        # Email already exists
        return False


def get_user_by_email(email: str) -> sqlite3.Row | None:
    """
    Fetches a user row by email address.

    Returns:
        sqlite3.Row with id, name, email, password_hash — or None if not found.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, email, password_hash, created_at FROM users WHERE email = ?",
        (email.strip().lower(),),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    """Fetches a user row by user ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, email, created_at FROM users WHERE id = ?",
        (user_id,),
    )
    row = cursor.fetchone()
    conn.close()
    return row


# ─────────────────────────────────────────────────────────────────────────────
# STATS OPERATIONS
# ─────────────────────────────────────────────────────────────────────────────

def get_user_stats(user_id: int) -> dict:
    """
    Returns the user's learning statistics as a plain dict.
    Creates a stats row if one doesn't exist yet.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM user_stats WHERE user_id = ?",
        (user_id,),
    )
    row = cursor.fetchone()

    if not row:
        # Auto-create missing stats row
        cursor.execute("INSERT INTO user_stats (user_id) VALUES (?)", (user_id,))
        conn.commit()
        cursor.execute("SELECT * FROM user_stats WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()

    conn.close()

    topics = [t for t in row["topics_visited"].split(",") if t] if row["topics_visited"] else []
    favorites = [f for f in row["favorites"].split(",") if f] if row["favorites"] else []
    try:
        quiz_scores = json.loads(row["quiz_scores"])
    except:
        quiz_scores = {}

    return {
        "topics_visited":  topics,
        "favorites":       favorites,
        "quiz_scores":     quiz_scores,
        "total_xp":        row["total_xp"],
        "quizzes_taken":   row["quizzes_taken"],
        "challenges_done": row["challenges_done"],
        "last_active":     row["last_active"],
    }


def update_user_stats(user_id: int, stats: dict = None, **kwargs) -> None:
    """
    Updates the user's stats row with new values from the session.
    Accepts kwargs to match ui.py expectations.
    """
    if stats is None:
        stats = kwargs
    else:
        stats.update(kwargs)

    xp = stats.get("xp", stats.get("total_xp", 0))
    visited = stats.get("visited_topics", stats.get("topics_visited", []))
    topics_str = ",".join(visited)
    fav_str = ",".join(stats.get("favorites", []))
    scores_str = json.dumps(stats.get("quiz_scores", {}))
    challenges = stats.get("challenges_completed", stats.get("challenges_done", 0))
    quizzes = stats.get("quizzes_taken", len(stats.get("quiz_scores", {})))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE user_stats
        SET topics_visited  = ?,
            total_xp        = ?,
            quizzes_taken   = ?,
            challenges_done = ?,
            favorites       = ?,
            quiz_scores     = ?,
            last_active     = ?
        WHERE user_id = ?
    """, (
        topics_str,
        xp,
        quizzes,
        challenges,
        fav_str,
        scores_str,
        datetime.now().isoformat(),
        user_id,
    ))
    conn.commit()
    conn.close()


def update_password(email: str, new_hash: str) -> bool:
    """Updates a user's password hash by email."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE email = ?",
        (new_hash, email.strip().lower()),
    )
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


# Initialise DB on import
init_db()
