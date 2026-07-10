"""
app.py
------
Purpose : Entry point for PyBuddy. Handles page routing and auth gating.
Run with:
    python -m streamlit run app.py
"""

import streamlit as st
from auth import is_logged_in, logout, restore_session
from auth_ui import render_auth_portal, render_dashboard_page, render_profile_page
from ui import inject_custom_css, render_sidebar, render_main_content
from database import update_user_stats


def configure_page() -> None:
    st.set_page_config(
        page_title="PyBuddy",
        page_icon="🐍",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def _save_stats() -> None:
    user_id = st.session_state.get("user_id")
    if user_id:
        update_user_stats(user_id, {
            "topics_visited":  st.session_state.get("visited_topics", []),
            "total_xp":        st.session_state.get("total_xp", 0),
            "quizzes_taken":   st.session_state.get("quizzes_taken", 0),
            "challenges_done": st.session_state.get("challenges_done", 0),
            "favorites":       st.session_state.get("favorites", []),
        })


def main() -> None:
    # Try to restore session from persistent token on every rerun
    if not is_logged_in():
        restore_session()

    if not is_logged_in():
        render_auth_portal()
        return

    inject_custom_css()
    page, difficulty, _ = render_sidebar()

    if page == "📊 Dashboard":
        render_dashboard_page()
    elif page == "👤 Profile":
        render_profile_page()
    elif page == "🚪 Logout":
        _save_stats()
        logout()
        st.rerun()
    else:
        render_main_content(difficulty)


configure_page()

if __name__ == "__main__":
    main()
else:
    main()
