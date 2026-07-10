"""
coding_challenge.py
-------------------
Purpose : Handles the entire interactive Mini Coding Challenge feature.
          Completely separate from ui.py to keep each file focused.

Workflow:
    1. Generate Challenge  — AI creates a problem, no solution shown
    2. Code Editor         — user writes Python code in a text area
    3. Check My Code       — AI evaluates and returns a score card
    4. Show Solution       — reveals reference solution on demand
    5. Try Again           — clears code + feedback, keeps same challenge
    6. New Challenge       — generates a fresh challenge on same topic

Session State Keys (all prefixed with "cc_"):
    cc_challenge_text   : str  — the current challenge shown to user
    cc_topic            : str  — topic of current challenge
    cc_difficulty       : str  — difficulty of current challenge
    cc_feedback         : str  — AI evaluation result
    cc_solution         : str  — reference solution (fetched on demand)
    cc_show_solution    : bool — whether to show the solution
    cc_xp_awarded       : bool — whether XP was already awarded this session

Connects : ui.py calls render_coding_challenge(topic, difficulty)
           prompts.py provides the prompt builders
           ai_service.py provides generate_response()
"""

import re
import streamlit as st

from prompts import (
    prompt_mini_coding_challenge,
    prompt_challenge_solution,
    prompt_evaluate_code,
)
from ai_service import generate_response
from config import XP_REWARDS


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def render_coding_challenge(topic: str, difficulty: str) -> None:
    """
    Main entry point called from ui.py when Mini Coding Challenge is selected.

    Orchestrates the full workflow:
        No challenge yet → show Generate button
        Challenge exists → show editor + buttons + feedback

    Args:
        topic      : Selected Python topic.
        difficulty : Selected difficulty level.
    """
    # Reset challenge if topic or difficulty changed
    _check_topic_change(topic, difficulty)

    challenge = st.session_state.get("cc_challenge_text", "")

    if not challenge:
        _render_generate_section(topic, difficulty)
    else:
        _render_challenge_card(challenge, difficulty)
        _render_code_editor()
        _render_action_buttons(topic, difficulty, challenge)
        _render_feedback()
        _render_solution()
        _render_navigation_buttons(topic, difficulty)


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1 — GENERATE CHALLENGE
# ─────────────────────────────────────────────────────────────────────────────

def _check_topic_change(topic: str, difficulty: str) -> None:
    """
    Resets challenge state if the user switches topic or difficulty.
    Prevents showing a Variables challenge when Loops is selected.
    """
    if (st.session_state.get("cc_topic") != topic or
            st.session_state.get("cc_difficulty") != difficulty):
        _reset_challenge()
        st.session_state["cc_topic"]      = topic
        st.session_state["cc_difficulty"] = difficulty


def _render_generate_section(topic: str, difficulty: str) -> None:
    """Renders the initial 'Generate Challenge' screen."""
    xp = XP_REWARDS.get(difficulty, 10)
    stars = {"Beginner": "⭐", "Intermediate": "⭐⭐", "Advanced": "⭐⭐⭐"}
    star  = stars.get(difficulty, "⭐")

    # Info card
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #1E293B, #0F172A);
            border: 1px solid #4F46E5;
            border-radius: 16px;
            padding: 2rem 2.5rem;
            margin: 1rem 0;
            box-shadow: 0 4px 20px rgba(79,70,229,0.2);
        ">
            <h3 style="color:#A78BFA; font-family:'Manrope',sans-serif; margin-bottom:0.5rem;">
                🎮 Mini Coding Challenge
            </h3>
            <p style="color:#94A3B8; font-family:'Inter',sans-serif; margin-bottom:1.2rem;">
                Test your Python skills with an AI-generated coding challenge.
                Write your solution, get instant feedback, and earn XP!
            </p>
            <div style="display:flex; gap:16px; flex-wrap:wrap;">
                <div style="background:#0F172A; border:1px solid #334155; border-radius:10px;
                            padding:10px 18px; color:#E2E8F0; font-family:'Inter',sans-serif;">
                    📚 <strong>Topic:</strong> {topic}
                </div>
                <div style="background:#0F172A; border:1px solid #334155; border-radius:10px;
                            padding:10px 18px; color:#E2E8F0; font-family:'Inter',sans-serif;">
                    {star} <strong>Difficulty:</strong> {difficulty}
                </div>
                <div style="background:#0F172A; border:1px solid #4F46E5; border-radius:10px;
                            padding:10px 18px; color:#8B5CF6; font-family:'Inter',sans-serif;
                            font-weight:600;">
                    ⚡ Earn {xp} XP
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🎲 Generate Challenge", type="primary", use_container_width=True):
        with st.spinner("🎮 Generating your challenge..."):
            prompt   = prompt_mini_coding_challenge(topic, difficulty)
            response = generate_response(prompt)

        st.session_state["cc_challenge_text"] = response
        st.session_state["cc_topic"]          = topic
        st.session_state["cc_difficulty"]     = difficulty
        st.session_state["cc_xp_awarded"]     = False
        st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2 — CHALLENGE CARD
# ─────────────────────────────────────────────────────────────────────────────

def _render_challenge_card(challenge: str, difficulty: str) -> None:
    """
    Displays the challenge inside a styled card.
    Renders markdown including code blocks with st.code().
    """
    st.markdown(
        """
        <div style="
            background:#1E293B; border:1px solid #334155;
            border-radius:14px; padding:1.5rem 2rem; margin-bottom:1rem;
            box-shadow: 0 2px 12px rgba(0,0,0,0.3);
        ">
            <p style="color:#64748B; font-size:0.75rem; font-family:'Inter',sans-serif;
                      text-transform:uppercase; letter-spacing:0.1em; margin-bottom:0.5rem;">
                Your Challenge
            </p>
        """,
        unsafe_allow_html=True,
    )
    _render_content_with_code(challenge)
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3 — CODE EDITOR
# ─────────────────────────────────────────────────────────────────────────────

def _render_code_editor() -> None:
    """
    Renders the code editor section.
    Uses st.text_area with JetBrains Mono font styling.
    """
    st.markdown("### ✍️ Write Your Solution")
    st.caption("Type your Python code below. Take your time — no rush!")

    st.text_area(
        label="Code Editor",
        placeholder="# Write your Python solution here...\n\n",
        height=260,
        key="cc_user_code",
        label_visibility="collapsed",
        help="Write your Python code here and click 'Check My Code' when ready.",
    )


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4 — ACTION BUTTONS
# ─────────────────────────────────────────────────────────────────────────────

def _render_action_buttons(topic: str, difficulty: str, challenge: str) -> None:
    """
    Renders Check My Code and Show Solution buttons side by side.

    Args:
        topic      : Current topic.
        difficulty : Current difficulty.
        challenge  : Current challenge text (sent to AI for evaluation).
    """
    col_check, col_solution = st.columns(2)

    with col_check:
        if st.button("✅ Check My Code", type="primary", use_container_width=True):
            user_code = st.session_state.get("cc_user_code", "").strip()

            if not user_code:
                st.warning("⚠️ Please write your code before checking.")
            else:
                with st.spinner("🔍 AI is evaluating your code..."):
                    prompt   = prompt_evaluate_code(topic, difficulty, challenge, user_code)
                    feedback = generate_response(prompt)

                st.session_state["cc_feedback"] = feedback

                # Award XP once per challenge attempt
                if not st.session_state.get("cc_xp_awarded", False):
                    score_val = _extract_score(feedback)
                    xp = XP_REWARDS.get(difficulty, 10)
                    st.session_state["total_xp"] = (
                        st.session_state.get("total_xp", 0) + xp
                    )
                    
                    if score_val >= 7:
                        st.session_state["challenges_completed"] = (
                            st.session_state.get("challenges_completed", 0) + 1
                        )
                        st.toast(f"🎉 Challenge Solved! ⚡ +{xp} XP earned!", icon="🎮")
                    else:
                        st.toast(f"👍 Good attempt! ⚡ +{xp} XP earned!", icon="🎮")
                        
                    st.session_state["cc_xp_awarded"] = True
                    
                    # Sync to SQLite immediately
                    from ui import sync_user_state_to_db
                    sync_user_state_to_db()

                st.rerun()

    with col_solution:
        if st.button("📖 Show Solution", use_container_width=True):
            if not st.session_state.get("cc_solution"):
                with st.spinner("📖 Fetching reference solution..."):
                    prompt   = prompt_challenge_solution(topic, difficulty, challenge)
                    solution = generate_response(prompt)
                st.session_state["cc_solution"] = solution

            st.session_state["cc_show_solution"] = True
            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5 — AI FEEDBACK CARD
# ─────────────────────────────────────────────────────────────────────────────

def _render_feedback() -> None:
    """
    Renders the AI evaluation result as a styled score card.
    Parses the score from the AI response and picks success/warning/error color.
    """
    feedback = st.session_state.get("cc_feedback", "")
    if not feedback:
        return

    st.markdown("---")
    st.markdown("### 📊 AI Evaluation")

    # Parse score for color coding
    score_val = _extract_score(feedback)
    if score_val >= 8:
        border_color = "#22C55E"   # green
        badge_color  = "#16A34A"
        badge_text   = "🌟 Excellent"
    elif score_val >= 5:
        border_color = "#F59E0B"   # yellow
        badge_color  = "#D97706"
        badge_text   = "👍 Good Attempt"
    else:
        border_color = "#EF4444"   # red
        badge_color  = "#DC2626"
        badge_text   = "💪 Keep Practicing"

    # Score badge
    st.markdown(
        f"""
        <div style="
            display:inline-flex; align-items:center; gap:12px;
            background:{badge_color}22; border:1px solid {badge_color};
            border-radius:10px; padding:10px 20px; margin-bottom:1rem;
        ">
            <span style="font-size:1.5rem; font-family:'Manrope',sans-serif;
                         font-weight:800; color:{badge_color};">
                {score_val}/10
            </span>
            <span style="color:#E2E8F0; font-family:'Inter',sans-serif; font-weight:500;">
                {badge_text}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Full feedback in a styled card
    st.markdown(
        f"""
        <div style="
            background:#1E293B; border-left:4px solid {border_color};
            border-radius:12px; padding:1.5rem 2rem; margin-top:0.5rem;
        ">
        """,
        unsafe_allow_html=True,
    )
    _render_content_with_code(feedback)
    st.markdown("</div>", unsafe_allow_html=True)


def _extract_score(feedback: str) -> int:
    """
    Extracts the numeric score from the AI feedback string.
    Looks for patterns like '8/10' or '**8/10**'.

    Returns:
        Integer score 0–10. Defaults to 5 if not found.
    """
    match = re.search(r"\b(\d{1,2})/10\b", feedback)
    if match:
        return min(int(match.group(1)), 10)
    return 5


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6 — REFERENCE SOLUTION
# ─────────────────────────────────────────────────────────────────────────────

def _render_solution() -> None:
    """
    Renders the reference solution only if the user clicked Show Solution.
    """
    if not st.session_state.get("cc_show_solution"):
        return

    solution = st.session_state.get("cc_solution", "")
    if not solution:
        return

    st.markdown("---")
    st.markdown(
        """
        <div style="background:#1E293B; border:1px solid #4F46E5;
                    border-radius:12px; padding:1rem 1.5rem; margin-bottom:0.5rem;">
            <p style="color:#8B5CF6; font-family:'Manrope',sans-serif;
                      font-weight:700; font-size:1rem; margin:0;">
                📖 Reference Solution
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _render_content_with_code(solution)


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7+8 — NAVIGATION BUTTONS
# ─────────────────────────────────────────────────────────────────────────────

def _render_navigation_buttons(topic: str, difficulty: str) -> None:
    """
    Renders Try Again and New Challenge buttons.
    Try Again  → clears code + feedback, keeps same challenge.
    New Challenge → generates a brand new challenge for same topic.
    """
    st.markdown("---")
    col_retry, col_new = st.columns(2)

    with col_retry:
        if st.button("🔄 Try Again", use_container_width=True):
            # Keep challenge, clear code and feedback only
            for key in ["cc_feedback", "cc_solution", "cc_show_solution",
                        "cc_user_code", "cc_xp_awarded"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    with col_new:
        if st.button("🎲 New Challenge", use_container_width=True):
            _reset_challenge()
            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _reset_challenge() -> None:
    """Clears all coding challenge session state keys."""
    keys = [
        "cc_challenge_text", "cc_feedback", "cc_solution",
        "cc_show_solution", "cc_user_code", "cc_xp_awarded",
    ]
    for key in keys:
        if key in st.session_state:
            del st.session_state[key]


def _render_content_with_code(text: str) -> None:
    """
    Renders text with proper code block handling.
    Python code blocks → st.code() with syntax highlighting.
    Other text → st.markdown().
    """
    parts = re.split(r"```(?:python)?(.*?)```", text, flags=re.DOTALL)
    for i, part in enumerate(parts):
        if i % 2 == 0:
            if part.strip():
                st.markdown(part)
        else:
            st.code(part.strip(), language="python")
