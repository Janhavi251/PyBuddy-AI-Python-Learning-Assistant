"""
auth_ui.py
----------
Purpose : All authentication UI pages for PyBuddy.
          Login, Sign Up, Forgot Password, and Profile pages.
          Matches the existing PyBuddy dark theme design system.
          Reference design: centered card with Email ID + Password fields,
          Remember me checkbox, Forgot Password link, LOGIN + REGISTER buttons.
Connects : app.py calls render_auth_portal() and render_profile_page().
           auth.py provides login(), signup(), logout() logic.
"""

import streamlit as st
import streamlit.components.v1 as _stc
from auth import login, signup, logout, get_current_user
from database import get_user_stats, update_user_stats, update_password, get_user_by_email
from auth import hash_password
from config import TOPICS, TOTAL_TOPICS


# ─────────────────────────────────────────────────────────────────────────────
# AUTH CSS
# ─────────────────────────────────────────────────────────────────────────────

# ── Auth-specific theme variable overrides ───────────────────────────────────
_AUTH_THEME_VARS = """
<style>
html, html[data-theme="Dark"] {
    --auth-bg:        radial-gradient(ellipse at top, #1b4f57 0%, #0c181a 60%, #070d0e 100%);
    --auth-card:      #0f1e23;
    --auth-border:    rgba(255,255,255,0.08);
    --auth-input-bg:  #1E243B;
    --auth-input-c:   #FFFFFF;
    --auth-label:     #A8B0C7;
    --auth-heading:   #FFFFFF;
    --auth-sec-bg:    #1E243B;
    --auth-sec-c:     #77D9FF;
    --auth-sec-b:     rgba(255,255,255,0.08);
    --auth-link:      #56F0C7;
    --auth-link-hov:  #77D9FF;
    --auth-shadow:    rgba(0,0,0,0.45);
}
html[data-theme="Light"] {
    --auth-bg:        radial-gradient(ellipse at top, #d0f0f7 0%, #eef6fa 60%, #f4f9fb 100%);
    --auth-card:      #FFFFFF;
    --auth-border:    rgba(0,0,0,0.10);
    --auth-input-bg:  #F8FAFC;
    --auth-input-c:   #0F172A;
    --auth-label:     #475569;
    --auth-heading:   #0F172A;
    --auth-sec-bg:    #EEF2FF;
    --auth-sec-c:     #4F46E5;
    --auth-sec-b:     rgba(0,0,0,0.10);
    --auth-link:      #0891B2;
    --auth-link-hov:  #0369A1;
    --auth-shadow:    rgba(0,0,0,0.10);
}
</style>
"""

_AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

[data-testid="stSidebar"], [data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent !important; box-shadow: none !important; }

[data-testid="stAppViewContainer"] {
    background: var(--auth-bg) !important;
    transition: background 0.4s ease !important;
}
[data-testid="block-container"] {
    padding-top: 2vh !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}
[data-testid="InputInstructions"],
small.st-emotion-cache-ue6h4q, .st-emotion-cache-ue6h4q { display: none !important; }

[data-testid="stForm"] {
    background-color: var(--auth-card) !important;
    width: 100% !important; min-width: 400px !important; max-width: 600px !important;
    margin: 0 auto !important;
    border: 1px solid var(--auth-border) !important;
    border-radius: 18px !important; padding: 32px !important;
    box-shadow: 0 8px 32px var(--auth-shadow) !important;
    backdrop-filter: blur(10px) !important;
    animation: fadeIn 0.5s ease-out forwards;
    transition: background 0.4s ease, border-color 0.4s ease !important;
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
@media (max-width: 480px) {
    [data-testid="stForm"] { min-width: 300px !important; padding: 24px !important; }
}

[data-testid="stForm"] input {
    height: 48px !important;
    background: var(--auth-input-bg) !important;
    border: 1px solid var(--auth-border) !important;
    border-radius: 12px !important;
    color: var(--auth-input-c) !important;
    font-family: 'Poppins', sans-serif !important;
    font-size: 0.95rem !important;
    transition: all 0.3s ease !important;
}
[data-testid="stForm"] input:focus {
    border-color: #56F0C7 !important;
    box-shadow: 0 0 10px rgba(86,240,199,0.2) !important;
    outline: none !important;
}
[data-testid="stForm"] label, [data-testid="stForm"] p {
    font-family: 'Poppins', sans-serif !important;
    color: var(--auth-label) !important;
    transition: color 0.3s ease !important;
}
h1, h2, h3 {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 700 !important;
    color: var(--auth-heading) !important;
    transition: color 0.3s ease !important;
}

div.stButton > button[kind="primary"],
[data-testid="stForm"] button[kind="primary"] {
    background: #14B8A6 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 14px !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.7rem !important;
    box-shadow: 0 4px 14px rgba(20, 184, 166, 0.35) !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
div.stButton > button[kind="primary"]:hover,
[data-testid="stForm"] button[kind="primary"]:hover {
    background: #0F9E8F !important;
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 6px 20px rgba(20, 184, 166, 0.5) !important;
}
div.stButton > button[kind="primary"]:active,
[data-testid="stForm"] button[kind="primary"]:active {
    background: #0C7F73 !important;
    transform: translateY(0) !important;
}

div.stButton > button:not([kind="primary"]),
[data-testid="stForm"] button[kind="secondary"] {
    background: var(--auth-sec-bg) !important;
    color: var(--auth-sec-c) !important;
    border: 1px solid var(--auth-sec-b) !important;
    border-radius: 14px !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important; padding: 0.7rem !important;
    transition: all 0.3s ease !important; width: 100% !important;
}
div.stButton > button:not([kind="primary"]):hover,
[data-testid="stForm"] button[kind="secondary"]:hover {
    opacity: 0.85 !important;
}

[data-testid="stCheckbox"] label {
    font-size: 0.85rem !important;
    color: var(--auth-label) !important;
}
[data-testid="stForm"] [data-testid="column"]:nth-of-type(2) button {
    background: transparent !important; border: none !important;
    color: var(--auth-link) !important;
    box-shadow: none !important; padding: 0 !important;
    text-align: right !important; font-weight: 500 !important; float: right !important;
}
[data-testid="stForm"] [data-testid="column"]:nth-of-type(2) button:hover {
    color: var(--auth-link-hov) !important;
    text-decoration: underline !important; transform: none !important;
}

/* Hide broken password toggle */
[data-testid="stTextInput"] button,
button[aria-label="Show password text"],
button[aria-label="Hide password text"] {
    display: none !important; opacity: 0 !important;
    pointer-events: none !important; visibility: hidden !important; font-size: 0 !important;
}
[data-testid="stTextInput"] { color: transparent !important; }
[data-testid="stTextInput"] input { color: var(--auth-input-c) !important; }
[data-testid="stTextInput"] span,
[data-testid="stTextInput"] div:not([data-baseweb="input"]) { color: transparent !important; }
</style>
"""


def inject_auth_css() -> None:
    """Injects auth CSS with dark/light theme support."""
    theme = st.session_state.get("theme", "Dark")
    # Inject theme variable definitions
    st.markdown(_AUTH_THEME_VARS, unsafe_allow_html=True)
    st.markdown(_AUTH_CSS, unsafe_allow_html=True)
    # Stamp data-theme on <html> so CSS variables resolve correctly
    _stc.html(f"""
    <script>
    (function(){{
        document.documentElement.setAttribute('data-theme', '{theme}');
    }})();
    </script>
    """, height=0)


# ─────────────────────────────────────────────────────────────────────────────
# AUTH PORTAL (Login + Signup tabs)
# ─────────────────────────────────────────────────────────────────────────────

def render_auth_portal() -> None:
    """
    Main auth entry point. Shows Login by default.
    Switches to Sign Up or Forgot Password based on session state.
    """
    inject_auth_css()

    # ── Floating theme toggle (top-right corner) ──────────────────────────────
    current_theme = st.session_state.get("theme", "Dark")
    toggle_label  = "☀️ Light Mode" if current_theme == "Dark" else "🌙 Dark Mode"
    _, btn_col = st.columns([6, 1])
    with btn_col:
        if st.button(toggle_label, key="auth_theme_toggle", help="Switch theme"):
            st.session_state["theme"] = "Light" if current_theme == "Dark" else "Dark"
            st.rerun()

    # Page switcher stored in session state
    page = st.session_state.get("auth_page", "login")

    if page == "login":
        _render_login_page()
    elif page == "signup":
        _render_signup_page()
    elif page == "forgot":
        _render_forgot_password_page()


# ─────────────────────────────────────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────────────────────────────────────

def _render_login_page() -> None:
    """Renders the login form — professional, centered, all inside the card."""
    with st.form("login_form", clear_on_submit=False):
        # ── Logo and Title inside the card ──
        st.markdown(
            """
            <div style="text-align:center; margin-bottom:1.5rem;">
                <img src="https://upload.wikimedia.org/wikipedia/commons/c/c3/Python-logo-notext.svg"
                     width="48" style="margin-bottom:12px; opacity:0.9;"/>
                <p style="font-family:'Inter',sans-serif; font-size:0.75rem; font-weight:600;
                          color:#A8B0C7; letter-spacing:0.1em; text-transform:uppercase; margin:0 0 4px 0;">
                    Welcome back
                </p>
                <h2 style="font-family:'Inter',sans-serif; font-size:1.5rem; font-weight:700;
                           color:#FFFFFF; letter-spacing:-0.02em; margin:0;">
                    Sign in to PyBuddy
                </h2>
            </div>
            """,
            unsafe_allow_html=True,
        )

        email = st.text_input("Email Address", placeholder="Enter your email address", key="login_email")
        password = st.text_input("Password", placeholder="Enter your password", type="password", key="login_password")

        # ── Remember Me & Forgot Password in same row ──
        col1, col2 = st.columns([1, 1])
        with col1:
            st.checkbox("Remember me", value=True, key="remember_me")
        with col2:
            # We style this button to look like a link using CSS
            forgot_clicked = st.form_submit_button("Forgot password?", use_container_width=True)

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        login_clicked = st.form_submit_button("Sign In", type="primary", use_container_width=True)
        create_account_clicked = st.form_submit_button("Create an account", type="secondary", use_container_width=True)

    # ── Action Handlers ──
    if forgot_clicked:
        st.session_state["auth_page"] = "forgot"
        st.rerun()

    if create_account_clicked:
        st.session_state["auth_page"] = "signup"
        st.rerun()

    if login_clicked:
        from auth import validate_email

        # Client-side format check before calling the server
        if not email.strip():
            st.error("❌ Please enter your email address.")
        elif not validate_email(email):
            st.error("❌ Please enter a valid email address.")
            st.markdown(
                """
                <p style="font-family:'Poppins',sans-serif; font-size:0.8rem;
                           color:#94A3B8; margin-top:4px;">
                    Valid examples: <code>janhavi@gmail.com</code> &nbsp;
                    <code>student@college.edu</code>
                </p>
                """,
                unsafe_allow_html=True,
            )
        elif not password.strip():
            st.error("❌ Please enter your password.")
        else:
            remember = st.session_state.get("remember_me", True)
            success, error = login(email, password, remember)
            if success:
                st.success(f"✅ Welcome back, **{st.session_state['user_name']}**!")
                st.rerun()
            else:
                st.error(error)


# ─────────────────────────────────────────────────────────────────────────────
# SIGN UP PAGE
# ─────────────────────────────────────────────────────────────────────────────

def _render_signup_page() -> None:
    """Renders the registration form."""
    with st.form("signup_form", clear_on_submit=False):
        st.markdown(
            """
            <div style="text-align:center; margin-bottom:1.5rem;">
                <p style="font-family:'Inter',sans-serif; font-size:0.75rem; font-weight:600;
                          color:#A8B0C7; letter-spacing:0.1em; text-transform:uppercase; margin:0 0 4px 0;">
                    Get started
                </p>
                <h2 style="font-family:'Inter',sans-serif; font-size:1.5rem; font-weight:700;
                           color:#FFFFFF; letter-spacing:-0.02em; margin:0;">
                    Create your account
                </h2>
            </div>
            """,
            unsafe_allow_html=True,
        )

        name = st.text_input("Full Name", placeholder="Your full name", key="signup_name")
        email = st.text_input("Email Address", placeholder="Enter your email address", key="signup_email")
        password = st.text_input("Password", placeholder="Min. 6 characters", type="password", key="signup_password")
        confirm = st.text_input("Confirm Password", placeholder="Re-enter password", type="password", key="signup_confirm")

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        signup_clicked = st.form_submit_button("Create Account", type="primary", use_container_width=True)
        back_clicked = st.form_submit_button("← Back to Sign In", type="secondary", use_container_width=True)

    if back_clicked:
        st.session_state["auth_page"] = "login"
        st.rerun()

    if signup_clicked:
        success, error = signup(name, email, password, confirm)
        if success:
            st.success("Account created. Please sign in.")
            st.session_state["auth_page"] = "login"
            st.rerun()
        else:
            st.error(f"❌ {error}")


# ─────────────────────────────────────────────────────────────────────────────
# FORGOT PASSWORD PAGE
# ─────────────────────────────────────────────────────────────────────────────

def _render_forgot_password_page() -> None:
    """Renders the forgot password form."""
    with st.form("forgot_form", clear_on_submit=False):
        st.markdown(
            """
            <div style="text-align:center; margin-bottom:1.5rem;">
                <p style="font-family:'Inter',sans-serif; font-size:0.75rem; font-weight:600;
                          color:#A8B0C7; letter-spacing:0.1em; text-transform:uppercase; margin:0 0 4px 0;">
                    Account recovery
                </p>
                <h2 style="font-family:'Inter',sans-serif; font-size:1.5rem; font-weight:700;
                           color:#FFFFFF; letter-spacing:-0.02em; margin:0;">
                    Reset your password
                </h2>
            </div>
            """,
            unsafe_allow_html=True,
        )

        email = st.text_input("Email Address", placeholder="Enter your email address", key="forgot_email")
        new_password = st.text_input("New Password", placeholder="Min. 6 characters", type="password", key="forgot_new_pw")
        confirm = st.text_input("Confirm New Password", placeholder="Re-enter new password", type="password", key="forgot_confirm_pw")

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        reset_clicked = st.form_submit_button("Reset Password", type="primary", use_container_width=True)
        back_clicked = st.form_submit_button("← Back to Sign In", type="secondary", use_container_width=True)

    if back_clicked:
        st.session_state["auth_page"] = "login"
        st.rerun()

    if reset_clicked:
        if not email.strip():
            st.error("❌ Please enter your email address.")
        elif len(new_password) < 6:
            st.error("❌ Password must be at least 6 characters.")
        elif new_password != confirm:
            st.error("❌ Passwords do not match.")
        else:
            user = get_user_by_email(email)
            if not user:
                st.error("❌ No account found with this email.")
            else:
                new_hash = hash_password(new_password)
                update_password(email, new_hash)
                st.success("✅ Password reset successfully! Please log in.")
                st.session_state["auth_page"] = "login"
                st.rerun()


def render_dashboard_page() -> None:
    """
    Personalized dashboard shown after login.
    Displays name, progress, XP, quiz count, and challenge stats.
    """
    user  = get_current_user()
    if not user:
        return

    stats = {
        "topics_visited":  st.session_state.get("visited_topics", []),
        "total_xp":        st.session_state.get("total_xp", 0),
        "quizzes_taken":   st.session_state.get("quizzes_taken", 0),
        "challenges_done": st.session_state.get("challenges_done", 0),
    }

    # ── Welcome Banner ────────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #1E293B, #0F172A);
            border: 1px solid #4F46E5;
            border-radius: 16px;
            padding: 2rem 2.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 24px rgba(79,70,229,0.2);
        ">
            <h2 style="font-family:'Manrope',sans-serif; color:#A78BFA;
                       font-size:1.6rem; font-weight:800; margin-bottom:0.3rem;">
                👋 Welcome back, {user['name']}!
            </h2>
            <p style="color:#A8B0C7; font-family:'Inter',sans-serif; margin:0;">
                📧 {user['email']}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Stats Cards ───────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)

    visited_count = len(stats["topics_visited"])

    with c1:
        st.markdown(_stat_card("📚", "Topics Explored",
                               f"{visited_count}/{TOTAL_TOPICS}", "#4F46E5"), unsafe_allow_html=True)
    with c2:
        st.markdown(_stat_card("⚡", "XP Earned",
                               f"{stats['total_xp']} XP", "#8B5CF6"), unsafe_allow_html=True)
    with c3:
        st.markdown(_stat_card("🎯", "Quizzes Taken",
                               str(stats["quizzes_taken"]), "#22C55E"), unsafe_allow_html=True)
    with c4:
        st.markdown(_stat_card("🎮", "Challenges Done",
                               str(stats["challenges_done"]), "#F59E0B"), unsafe_allow_html=True)

    st.markdown("---")

    # ── Learning Progress ─────────────────────────────────────────────────────
    st.subheader("📊 Learning Progress")
    progress = visited_count / TOTAL_TOPICS if TOTAL_TOPICS > 0 else 0
    st.progress(progress)
    st.caption(f"**{visited_count} of {TOTAL_TOPICS}** topics explored this session")

    if stats["topics_visited"]:
        st.markdown("**✅ Topics covered:**")
        # Show as a grid of badges
        badges = "  ".join([f"`{t}`" for t in stats["topics_visited"]])
        st.markdown(badges)

        # Show remaining topics
        remaining = [t for t in TOPICS if t not in stats["topics_visited"]]
        if remaining:
            st.markdown("**⏳ Topics remaining:**")
            rem_badges = "  ".join([f"`{t}`" for t in remaining])
            st.markdown(rem_badges)
    else:
        st.info("💡 Start learning to track your progress! Select a topic and click Generate.")

    st.markdown("---")

    # ── Quick Start ───────────────────────────────────────────────────────────
    st.subheader("🚀 Quick Start")
    st.markdown("Head to the **🏠 Learning Buddy** section from the sidebar to start learning!")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(
            """
            <div style="background:var(--bg-card-2); border:1px solid var(--border);
                        border-radius:12px; padding:1.2rem; transition:background 0.3s;">
                <p style="color:#8B5CF6; font-weight:700; margin-bottom:0.4rem;">
                    🎯 Recommended Next
                </p>
                <p style="color:var(--text-body); font-size:0.88rem; margin:0;">
                    Try <strong>Mini Coding Challenge</strong> on any topic to earn XP!
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_b:
        st.markdown(
            """
            <div style="background:var(--bg-card-2); border:1px solid var(--border);
                        border-radius:12px; padding:1.2rem; transition:background 0.3s;">
                <p style="color:#22C55E; font-weight:700; margin-bottom:0.4rem;">
                    📖 Start Here
                </p>
                <p style="color:var(--text-body); font-size:0.88rem; margin:0;">
                    Select <strong>Variables</strong> → <strong>Explain Concept</strong> if you're new.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _stat_card(icon: str, label: str, value: str, color: str) -> str:
    """Returns HTML for a stat card that respects the current theme."""
    return f"""
    <div style="
        background:var(--bg-card-2); border:1px solid var(--border);
        border-top: 3px solid {color};
        border-radius:12px; padding:1.2rem 1rem;
        text-align:center; transition: background 0.3s ease;
    ">
        <div style="font-size:1.6rem; margin-bottom:4px;">{icon}</div>
        <div style="color:{color}; font-size:1.4rem; font-weight:800; line-height:1.2;">
            {value}
        </div>
        <div style="color:var(--text-body); font-size:0.78rem; margin-top:4px;">
            {label}
        </div>
    </div>
    """


# ─────────────────────────────────────────────────────────────────────────────
# PROFILE PAGE
# ─────────────────────────────────────────────────────────────────────────────

def render_profile_page() -> None:
    """Renders the user profile page with account info and change password."""
    user = get_current_user()
    if not user:
        return

    st.markdown("# 👤 My Profile")
    st.markdown("---")

    col1, col2 = st.columns([1, 2])

    with col1:
        # Avatar placeholder
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, #4F46E5, #8B5CF6);
                border-radius: 50%; width: 100px; height: 100px;
                display: flex; align-items: center; justify-content: center;
                font-size: 2.5rem; margin: 0 auto 1rem auto;
                font-weight:800; color:white;
            ">
                {user['name'][0].upper()}
            </div>
            <p style="text-align:center; color:#A78BFA;
                      font-weight:700; font-size:1.1rem; margin:0;">
                {user['name']}
            </p>
            <p style="text-align:center; color:var(--text-body);
                      font-size:0.82rem; margin:4px 0 0 0;">
                {user['email']}
            </p>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown("### 📋 Account Info")
        st.markdown(f"**Name:** {user['name']}")
        st.markdown(f"**Email:** {user['email']}")
        st.markdown(f"**XP Earned:** ⚡ {st.session_state.get('total_xp', 0)} XP")
        st.markdown(f"**Topics Explored:** 📚 {len(st.session_state.get('visited_topics', []))}/{TOTAL_TOPICS}")

    st.markdown("---")
    st.markdown("### 🔒 Change Password")

    with st.form("change_password_form"):
        current_pw  = st.text_input("Current Password", type="password")
        new_pw      = st.text_input("New Password (min. 6 chars)", type="password")
        confirm_pw  = st.text_input("Confirm New Password", type="password")
        save_clicked = st.form_submit_button("💾 Save New Password", type="primary")

    if save_clicked:
        from database import get_user_by_email as _get
        from auth import verify_password as _verify
        db_user = _get(user["email"])
        if not _verify(current_pw, db_user["password_hash"]):
            st.error("❌ Current password is incorrect.")
        elif len(new_pw) < 6:
            st.error("❌ New password must be at least 6 characters.")
        elif new_pw != confirm_pw:
            st.error("❌ New passwords do not match.")
        else:
            new_hash = hash_password(new_pw)
            update_password(user["email"], new_hash)
            from session_store import delete_all_sessions_for_email
            delete_all_sessions_for_email(user["email"])
            st.success("✅ Password updated. Please sign in again.")
