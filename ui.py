"""
ui.py
-----
Purpose : All Streamlit UI rendering functions for PyBuddy.
          Responsible ONLY for what the user sees and interacts with.
Connects : app.py calls page-specific rendering functions.
           database.py manages user details and learning statistics.
           auth.py handles user authentication logic.
"""

import re
import json
import textwrap
import streamlit as st
import streamlit.components.v1

from config import (
    APP_DEVELOPER,
    APP_VERSION,
    APP_FRAMEWORK,
    APP_AI_MODEL,
    APP_PURPOSE,
    TOPICS,
    TOTAL_TOPICS,
    ACTIVITIES,
    IMPLEMENTED_ACTIVITIES,
    INPUT_ACTIVITIES,
    DIFFICULTY_LEVELS,
    XP_REWARDS,
)
from prompts import get_prompt
from ai_service import generate_response
from coding_challenge import render_coding_challenge
import database
import auth


# ─────────────────────────────────────────────────────────────────────────────
# PREMIUM DESIGN SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
# Fonts  : Manrope (headings) · Inter (body) · JetBrains Mono (code)
# Colors : #0F172A bg · #1E293B cards · #4F46E5 primary · #8B5CF6 secondary
#          #22C55E success · #F59E0B warning · #E2E8F0 text
# ─────────────────────────────────────────────────────────────────────────────

_FONT_IMPORT = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
"""

# ── Theme Color Palettes ─────────────────────────────────────────────────────
# Defined as CSS custom properties under [data-theme] selectors.
# inject_custom_css() stamps the correct theme onto <html data-theme="...">
# on every Streamlit rerun, so switching is instant.

_CSS_THEME_VARS = """
/* ── DARK THEME (default) ── */
html, html[data-theme="Dark"] {
    --bg-app:       #0B1020;
    --bg-sidebar:   #111827;
    --bg-card:      #161B2F;
    --bg-card-2:    #1E243B;
    --bg-input:     #1E243B;
    --bg-code:      #0B1020;
    --border:       rgba(255, 255, 255, 0.08);
    --border-subtle:rgba(255, 255, 255, 0.06);
    --text-primary: #FFFFFF;
    --text-body:    #A8B0C7;
    --text-muted:   #6B7280;
    --text-strong:  #FFFFFF;
    --text-link:    #77D9FF;
    --nav-inactive: #111827;
    --nav-hover:    rgba(255,255,255,0.05);
    --btn-secondary-bg: #1E243B;
    --btn-secondary-color: #77D9FF;
    --shadow:       rgba(0,0,0,0.2);
}

/* ── LIGHT THEME ── */
html[data-theme="Light"] {
    --bg-app:       #F0F4FF;
    --bg-sidebar:   #E8EDF8;
    --bg-card:      #FFFFFF;
    --bg-card-2:    #F4F7FF;
    --bg-input:     #FFFFFF;
    --bg-code:      #F1F5F9;
    --border:       rgba(0, 0, 0, 0.1);
    --border-subtle:rgba(0, 0, 0, 0.07);
    --text-primary: #0F172A;
    --text-body:    #334155;
    --text-muted:   #64748B;
    --text-strong:  #0F172A;
    --text-link:    #4F46E5;
    --nav-inactive: #FFFFFF;
    --nav-hover:    rgba(79,70,229,0.06);
    --btn-secondary-bg: #EEF2FF;
    --btn-secondary-color: #4F46E5;
    --shadow:       rgba(0,0,0,0.08);
}
"""

_CSS_AI_THEME = """
/* ── Typography & Global ── */
[data-testid="stMarkdownContainer"] *,
.ai-card *, .ai-card-secondary *,
label, p, li {
    font-family: 'Poppins', sans-serif !important;
}
/* Fix broken Streamlit material icons due to global font override */
.material-icons, .material-symbols-rounded, .material-symbols-outlined,
[class*="material"], [class*="icon"],
summary span, summary svg {
    font-family: "Material Symbols Rounded", "Material Icons", sans-serif !important;
}
[data-testid="stMarkdownContainer"] p, 
[data-testid="stMarkdownContainer"] li {
    color: var(--text-body) !important;
}
h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    font-weight: 700 !important;
    color: var(--text-primary) !important;
    font-family: 'Poppins', sans-serif !important;
}
strong, b { color: var(--text-strong) !important; font-weight: 600 !important; }
code, pre, [data-testid="stCode"] * { font-family: 'JetBrains Mono', monospace !important; }

/* ── App Background ── */
[data-testid="stAppViewContainer"] {
    background-color: var(--bg-app) !important;
    transition: background-color 0.3s ease !important;
}
[data-testid="block-container"] { background-color: transparent !important; }

/* ── Sidebar (Premium Modern Design) ── */
section[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border-right: 1px solid var(--border-subtle) !important;
    transition: background 0.3s ease !important;
    /* ── Sash / Resize Constraints ─────────────────────────────── */
    min-width: 220px !important;
    max-width: 420px !important;
    width: clamp(220px, 310px, 420px) !important;
    transition: width 0.2s ease, background 0.3s ease !important;
    overflow-x: hidden !important;
}

/* ── Sash Handle ── */
[data-testid="stSidebarResizeHandle"],
section[data-testid="stSidebar"] + div[style*="width: 6px"],
section[data-testid="stSidebar"] + div[style*="cursor: col-resize"] {
    width: 4px !important;
    background: rgba(86, 240, 199, 0.18) !important;
    cursor: col-resize !important;
    transition: background 0.25s ease, box-shadow 0.25s ease !important;
    border-radius: 0 4px 4px 0 !important;
}
[data-testid="stSidebarResizeHandle"]:hover,
section[data-testid="stSidebar"] + div[style*="width: 6px"]:hover,
section[data-testid="stSidebar"] + div[style*="cursor: col-resize"]:hover {
    background: rgba(86, 240, 199, 0.55) !important;
    box-shadow: 0 0 12px rgba(86, 240, 199, 0.5) !important;
    width: 4px !important;
}

/* ── Sidebar content scrollable within min/max bounds ── */
[data-testid="stSidebarUserContent"] {
    padding: 24px 16px !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
}

div[role="radiogroup"] {
    gap: 12px !important;
}

div[role="radiogroup"] label > div:not(:has(p)) { 
    display: none !important; 
}

/* Inactive Nav Item */
div[role="radiogroup"] > label {
    display: flex !important;
    align-items: center !important;
    background: var(--nav-inactive) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    height: 50px !important;
    padding: 0 16px !important;
    margin-bottom: 0 !important;
    transition: all 0.25s ease !important;
    cursor: pointer !important;
}
div[role="radiogroup"] > label:hover {
    background: var(--nav-hover) !important;
    transform: scale(1.02) !important;
}
div[role="radiogroup"] > label p {
    color: var(--text-body) !important;
    font-size: 0.95rem !important;
    font-weight: 500 !important;
    margin: 0 !important;
    font-family: 'Poppins', sans-serif !important;
}

/* Inactive Status Indicator */
div[role="radiogroup"] > label::before {
    content: "";
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: #4B5563;
    margin-right: 12px;
    transition: all 0.25s ease;
    flex-shrink: 0;
}

/* Active Nav Item */
div[role="radiogroup"] > label[data-baseweb="radio"]:has(input:checked) {
    background: linear-gradient(90deg, rgba(86,240,199,0.1), rgba(86,240,199,0.02)) !important;
    border: 1px solid rgba(86,240,199,0.3) !important;
    box-shadow: 0 0 10px rgba(86,240,199,0.1) !important;
}
div[role="radiogroup"] > label[data-baseweb="radio"]:has(input:checked) p {
    color: var(--text-primary) !important;
    font-weight: 600 !important;
}

/* Active Status Indicator */
div[role="radiogroup"] > label[data-baseweb="radio"]:has(input:checked)::before {
    background-color: #56F0C7 !important;
    box-shadow: 0 0 8px #56F0C7 !important;
}

/* ── Cards & Expanders ── */
div[data-testid="stExpander"], details {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 18px !important;
    box-shadow: 0 8px 32px var(--shadow) !important;
    backdrop-filter: blur(10px) !important;
}

/* ── Buttons ── */
div.stButton > button[kind="primary"] {
    background: #14B8A6 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 14px !important;
    font-family: 'Poppins', sans-serif !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    padding: 0.7rem 1.5rem !important;
    box-shadow: 0 4px 14px rgba(20, 184, 166, 0.35) !important;
    transition: all 0.2s ease !important;
}
div.stButton > button[kind="primary"]:hover {
    background: #0F9E8F !important;
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 6px 20px rgba(20, 184, 166, 0.5) !important;
}
div.stButton > button[kind="primary"]:active {
    background: #0C7F73 !important;
    transform: translateY(0) !important;
}
div.stButton > button:not([kind="primary"]) {
    background: var(--btn-secondary-bg) !important;
    color: var(--btn-secondary-color) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}
div.stButton > button:not([kind="primary"]):hover {
    background: var(--nav-hover) !important;
    border-color: var(--text-link) !important;
    color: var(--text-primary) !important;
}

/* ── Theme Toggle Button — Special Styling ── */
#theme_toggle_btn {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 50px !important;
    font-size: 1.2rem !important;
    height: 40px !important;
    width: 40px !important;
    box-shadow: 0 2px 12px var(--shadow) !important;
    transition: all 0.3s ease !important;
}
#theme_toggle_btn:hover {
    transform: rotate(20deg) scale(1.1) !important;
    box-shadow: 0 4px 20px rgba(86,240,199,0.3) !important;
}

/* ── Inputs ── */
textarea, input, div[data-baseweb="select"] > div {
    background-color: var(--bg-input) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}
[data-testid="stCode"] {
    background: var(--bg-code) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}

/* ── Progress ── */
div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #56F0C7, #62A8FF) !important;
    border-radius: 99px !important;
    box-shadow: 0 0 10px rgba(86, 240, 199, 0.4) !important;
}

/* ── Animations ── */
@keyframes float {
    0% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
    100% { transform: translateY(0px); }
}
@keyframes blink {
    0%, 96%, 98% { transform: scaleY(1); }
    97% { transform: scaleY(0.1); }
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
.robot-mascot { animation: float 4s ease-in-out infinite; filter: drop-shadow(0 0 15px rgba(86, 240, 199, 0.3)); }
.robot-eye { animation: blink 4s infinite; transform-origin: center; }
.fade-in { animation: fadeIn 0.6s ease-out forwards; }
.ai-card {
    background: var(--bg-card); border: 1px solid var(--border); border-radius: 18px;
    padding: 24px; box-shadow: 0 8px 32px var(--shadow); backdrop-filter: blur(10px);
    transition: background 0.3s ease;
}
.ai-card-secondary {
    background: var(--bg-card-2); border: 1px solid var(--border); border-radius: 16px; padding: 20px;
    transition: background 0.3s ease;
}
</style>
"""

def inject_custom_css() -> None:
    theme = st.session_state.get("theme", "Dark")

    # 1. Inject CSS theme variable definitions + component styles
    st.markdown(
        f"<style>{_FONT_IMPORT}{_CSS_THEME_VARS}{_CSS_AI_THEME}</style>",
        unsafe_allow_html=True,
    )

    # 2. Stamp data-theme on <html> so CSS variables resolve to the right palette.
    #    Also handles sidebar sash clamping in the same script injection.
    _THEME_AND_SASH_JS = f"""
    <script>
    (function() {{
        // ── Theme stamp ──────────────────────────────────────────────────────
        document.documentElement.setAttribute('data-theme', '{theme}');

        // ── Sidebar sash clamp ───────────────────────────────────────────────
        const SIDEBAR_MIN_PX = 220;
        const SIDEBAR_MAX_PX = 420;

        function clampSidebar() {{
            const sidebar = document.querySelector('section[data-testid="stSidebar"]');
            if (!sidebar) return;
            const rawWidth = parseInt(sidebar.style.width, 10);
            if (isNaN(rawWidth)) return;
            if (rawWidth < SIDEBAR_MIN_PX) sidebar.style.width = SIDEBAR_MIN_PX + 'px';
            else if (rawWidth > SIDEBAR_MAX_PX) sidebar.style.width = SIDEBAR_MAX_PX + 'px';
        }}

        const observer = new MutationObserver(function(mutations) {{
            mutations.forEach(function(m) {{
                if (m.attributeName === 'style') clampSidebar();
            }});
        }});

        function attachObserver() {{
            const sidebar = document.querySelector('section[data-testid="stSidebar"]');
            if (sidebar) {{
                observer.observe(sidebar, {{ attributes: true, attributeFilter: ['style'] }});
                clampSidebar();
            }} else {{
                setTimeout(attachObserver, 300);
            }}
        }}

        if (document.readyState === 'loading') {{
            document.addEventListener('DOMContentLoaded', attachObserver);
        }} else {{
            attachObserver();
        }}
    }})();
    </script>
    """
    st.components.v1.html(_THEME_AND_SASH_JS, height=0)

# ─────────────────────────────────────────────────────────────────────────────
# DATABASE SYNCHRONIZATION HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def sync_user_state_to_db() -> None:
    """
    Syncs the current user session state back to SQLite database.
    Ensures progress, favorites, and quiz scores are preserved.
    """
    if "user_id" in st.session_state:
        database.update_user_stats(
            user_id=st.session_state["user_id"],
            xp=st.session_state.get("total_xp", 0),
            visited_topics=st.session_state.get("visited_topics", []),
            favorites=st.session_state.get("favorites", []),
            quiz_scores=st.session_state.get("quiz_scores", {}),
            challenges_completed=st.session_state.get("challenges_completed", 0)
        )


def _init_session_state() -> None:
    """
    Initialises all session state keys with safe defaults on first load.
    """
    defaults = {
        "theme":             "Dark",
        "auth_view":         "login", # str — tracks active auth view ("login", "register", "forgot")
        "visited_topics":    [],      # list[str] — tracks progress
        "favorites":         [],      # list[str] — bookmarked topics
        "total_xp":          0,       # int — XP earned
        "quiz_scores":       {},      # dict[str, int] — topic -> best quiz score
        "challenges_completed": 0,    # int — challenge stats
        "response_text":     "",
        "response_label":    "",
        "response_activity": "",
        "selected_topic":    "",
        "selected_activity": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _clear_session() -> None:
    """
    Resets learning progress session keys for the current user.
    Preserves theme. Updates database.
    """
    st.session_state["visited_topics"] = []
    st.session_state["favorites"] = []
    st.session_state["response_text"] = ""
    st.session_state["response_label"] = ""
    st.session_state["response_activity"] = ""
    st.session_state["selected_topic"] = ""
    st.session_state["selected_activity"] = ""
    
    if "user_answer" in st.session_state:
        del st.session_state["user_answer"]
        
    sync_user_state_to_db()


# ─────────────────────────────────────────────────────────────────────────────
# AUTHENTICATION PORTAL UI
# ─────────────────────────────────────────────────────────────────────────────

def render_auth_portal() -> None:
    """
    Renders a custom login, registration, and forgot password interface 
    that matches the user's requested layout and design style.
    """
    # ── Custom CSS for exact visual matching ──
    auth_css = """
    <style>
    /* Full Page Background */
    [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at center, #1b4f57 0%, #0c181a 100%) !important;
    }
    
    /* Hide default Streamlit headers and sidebars on login screen */
    [data-testid="stHeader"] {
        background: transparent !important;
    }
    [data-testid="stSidebar"] {
        display: none !important;
    }
    
    /* Login Page Header */
    .user-login-header {
        font-family: 'Inter', sans-serif !important;
        font-weight: 300 !important;
        font-size: 24px !important;
        color: #cbd5e1 !important;
        letter-spacing: 5px !important;
        text-align: center !important;
        margin-top: 8vh !important;
        margin-bottom: 25px !important;
        text-transform: uppercase !important;
    }
    
    /* Input Fields Wrap */
    div[data-testid="stTextInput"] {
        margin-bottom: 12px !important;
    }
    
    /* Hide original label */
    div[data-testid="stTextInput"] label {
        display: none !important;
    }
    
    /* Styling of custom input blocks to match image */
    div[data-testid="stTextInput"] div[data-baseweb="input"] {
        background-color: #d1d8db !important;
        border: none !important;
        border-radius: 0px !important;
        padding: 0px !important;
    }
    
    div[data-testid="stTextInput"] input {
        background-color: #d1d8db !important;
        color: #1a2e33 !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        font-size: 16px !important;
        height: 52px !important;
        padding-left: 55px !important; /* spacing for background icon */
        border-radius: 0px !important;
        border: none !important;
    }
    
    div[data-testid="stTextInput"] input::placeholder {
        color: #64748b !important;
        opacity: 1 !important;
    }
    
    /* User icon decoration */
    .email-input-icon input {
        background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="%2364748b"><path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/></svg>') !important;
        background-repeat: no-repeat !important;
        background-position: 18px center !important;
        background-size: 20px 20px !important;
    }
    
    /* Lock icon decoration */
    .password-input-icon input {
        background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="%2364748b"><path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z"/></svg>') !important;
        background-repeat: no-repeat !important;
        background-position: 18px center !important;
        background-size: 20px 20px !important;
    }
    
    /* Checkbox Label */
    div[data-testid="stCheckbox"] label span {
        color: #a7b7ba !important;
        font-size: 14px !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Link Button alignment */
    .forgot-link-btn button {
        background: transparent !important;
        border: none !important;
        color: #a7b7ba !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 14px !important;
        font-style: italic !important;
        padding: 0px !important;
        margin: 0px !important;
        box-shadow: none !important;
        float: right !important;
        height: auto !important;
        line-height: normal !important;
        text-transform: none !important;
    }
    
    .forgot-link-btn button:hover {
        color: #ffffff !important;
        text-decoration: underline !important;
        background: transparent !important;
    }
    
    /* Buttons Custom Layout */
    div.login-btn-container button {
        background: #46717a !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 0px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        font-size: 15px !important;
        height: 48px !important;
        letter-spacing: 2px !important;
        box-shadow: none !important;
        width: 100% !important;
        text-transform: uppercase !important;
        margin-top: 10px !important;
    }
    div.login-btn-container button:hover {
        background: #54848f !important;
        color: #ffffff !important;
    }
    
    div.register-btn-container button {
        background: #091316 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 0px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        font-size: 15px !important;
        height: 48px !important;
        letter-spacing: 2px !important;
        box-shadow: none !important;
        width: 100% !important;
        text-transform: uppercase !important;
        margin-top: 15px !important;
        border: 1px solid #162a2f !important;
    }
    div.register-btn-container button:hover {
        background: #112226 !important;
        color: #ffffff !important;
        border: 1px solid #1c363d !important;
    }
    
    /* Transparent Form Containers */
    [data-testid="stForm"] {
        border: none !important;
        padding: 0 !important;
        background: transparent !important;
    }
    </style>
    """
    st.markdown(auth_css, unsafe_allow_html=True)
    
    active_view = st.session_state.get("auth_view", "login")
    
    _, col_center, _ = st.columns([1.1, 2.0, 1.1])
    
    with col_center:
        # ── 1. LOGIN VIEW ─────────────────────────────────────────────────────
        if active_view == "login":
            st.markdown("<div class='user-login-header'>User Login</div>", unsafe_allow_html=True)
            
            # Card Wrapper
            st.markdown(
                """
                <div style="background-color: #091316; border: 1px solid #162a2f; 
                            padding: 35px 30px; border-radius: 4px; box-shadow: 0 15px 35px rgba(0,0,0,0.5);">
                """, 
                unsafe_allow_html=True
            )
            
            with st.form("custom_login_form"):
                # Email Input with user icon
                st.markdown("<div class='email-input-icon'>", unsafe_allow_html=True)
                login_username = st.text_input("Username or Email", placeholder="Email ID / Username", key="login_username_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Password Input with lock icon
                st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                login_password = st.text_input("Password", type="password", placeholder="Password", key="login_password_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Checkbox & Forgot Password Link
                col_rem, col_fgt = st.columns(2)
                with col_rem:
                    st.checkbox("Remember me", value=True, key="login_remember_val")
                with col_fgt:
                    st.markdown("<div class='forgot-link-btn'>", unsafe_allow_html=True)
                    forgot_clicked = st.form_submit_button("Forgot Password?", key="forgot_nav_btn")
                    st.markdown("</div>", unsafe_allow_html=True)
                
                # Login Submit Button
                st.markdown("<div class='login-btn-container'>", unsafe_allow_html=True)
                login_clicked = st.form_submit_button("Login")
                st.markdown("</div>", unsafe_allow_html=True)
                
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Register Navigation Button (Outside Card)
            st.markdown("<div class='register-btn-container'>", unsafe_allow_html=True)
            register_nav = st.button("Register", key="register_nav_btn")
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Handle Actions
            if forgot_clicked:
                st.session_state["auth_view"] = "forgot"
                st.rerun()
            if register_nav:
                st.session_state["auth_view"] = "register"
                st.rerun()
            if login_clicked:
                success, result = auth.authenticate_user(login_username, login_password)
                if success:
                    st.session_state["user_id"] = result["id"]
                    st.session_state["username"] = result["username"]
                    st.session_state["full_name"] = result["full_name"]
                    st.session_state["email"] = result["email"]
                    st.session_state["total_xp"] = result["xp"]
                    st.session_state["visited_topics"] = json.loads(result["visited_topics"])
                    st.session_state["favorites"] = json.loads(result["favorites"])
                    st.session_state["quiz_scores"] = json.loads(result["quiz_scores"])
                    st.session_state["challenges_completed"] = result["challenges_completed"]
                    
                    st.success(f"Welcome back, {st.session_state.get('user_name', '')}! 👋")
                    st.rerun()
                else:
                    st.error(result)
                    
        # ── 2. REGISTRATION VIEW ──────────────────────────────────────────────
        elif active_view == "register":
            st.markdown("<div class='user-login-header'>User Registration</div>", unsafe_allow_html=True)
            
            st.markdown(
                """
                <div style="background-color: #091316; border: 1px solid #162a2f; 
                            padding: 35px 30px; border-radius: 4px; box-shadow: 0 15px 35px rgba(0,0,0,0.5);">
                """, 
                unsafe_allow_html=True
            )
            
            with st.form("custom_register_form"):
                st.markdown("<div class='email-input-icon'>", unsafe_allow_html=True)
                reg_fullname = st.text_input("Full Name", placeholder="Full Name", key="reg_fullname_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='email-input-icon'>", unsafe_allow_html=True)
                reg_username = st.text_input("Username", placeholder="Username", key="reg_username_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='email-input-icon'>", unsafe_allow_html=True)
                reg_email = st.text_input("Email", placeholder="Email ID", key="reg_email_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                reg_pass = st.text_input("Password", type="password", placeholder="Password (min. 6 chars)", key="reg_pass_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Confirm Password", key="reg_confirm_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                questions_list = [
                    "What was the name of your first pet?",
                    "What was the name of your first school?",
                    "In what city were you born?",
                    "What is your favorite book?"
                ]
                st.markdown("<p style='color:#a7b7ba; font-size:14px; margin-bottom:5px; margin-top:5px;'>Security Recovery Configuration</p>", unsafe_allow_html=True)
                reg_security_q = st.selectbox("Security Question", options=questions_list, label_visibility="collapsed")
                
                st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                reg_security_a = st.text_input("Security Answer", type="password", placeholder="Security Answer", key="reg_security_a_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='login-btn-container'>", unsafe_allow_html=True)
                signup_clicked = st.form_submit_button("Sign Up")
                st.markdown("</div>", unsafe_allow_html=True)
                
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Back To Login navigation
            st.markdown("<div class='register-btn-container'>", unsafe_allow_html=True)
            back_to_login = st.button("Back To Login", key="back_to_login_btn_reg")
            st.markdown("</div>", unsafe_allow_html=True)
            
            if back_to_login:
                st.session_state["auth_view"] = "login"
                st.rerun()
            if signup_clicked:
                success, msg = auth.register_user(
                    reg_username, reg_email, reg_pass, reg_confirm, reg_fullname, reg_security_q, reg_security_a
                )
                if success:
                    st.success(msg)
                    st.session_state["auth_view"] = "login"
                    st.rerun()
                else:
                    st.error(msg)
                    
        # ── 3. FORGOT PASSWORD VIEW ───────────────────────────────────────────
        elif active_view == "forgot":
            st.markdown("<div class='user-login-header'>Reset Password</div>", unsafe_allow_html=True)
            
            st.markdown(
                """
                <div style="background-color: #091316; border: 1px solid #162a2f; 
                            padding: 35px 30px; border-radius: 4px; box-shadow: 0 15px 35px rgba(0,0,0,0.5);">
                """, 
                unsafe_allow_html=True
            )
            
            with st.form("custom_forgot_form"):
                st.markdown("<div class='email-input-icon'>", unsafe_allow_html=True)
                forgot_username = st.text_input("Username", placeholder="Enter Username", key="forgot_user_val")
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Retrieve user configuration
                user = None
                if forgot_username:
                    user = database.get_user_by_username(forgot_username)
                    
                if user:
                    st.markdown(f"<p style='color:#a7b7ba; font-size:14px; margin-bottom:5px;'>Security Question: <em>{user['security_question']}</em></p>", unsafe_allow_html=True)
                    
                    st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                    forgot_answer = st.text_input("Answer", type="password", placeholder="Your Answer", key="forgot_answer_val")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                    forgot_new_pass = st.text_input("New Password", type="password", placeholder="New Password", key="forgot_new_pass_val")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    st.markdown("<div class='password-input-icon'>", unsafe_allow_html=True)
                    forgot_confirm_pass = st.text_input("Confirm New Password", type="password", placeholder="Confirm New Password", key="forgot_confirm_val")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    st.markdown("<div class='login-btn-container'>", unsafe_allow_html=True)
                    reset_clicked = st.form_submit_button("Reset Password")
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<p style='color:#f87171; font-size:14px;'>Enter a valid username in the box above to load your security question.</p>", unsafe_allow_html=True)
                    st.markdown("<div class='login-btn-container'>", unsafe_allow_html=True)
                    st.form_submit_button("Verify Username", disabled=False)
                    st.markdown("</div>", unsafe_allow_html=True)
                    reset_clicked = False
                    
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Back To Login navigation
            st.markdown("<div class='register-btn-container'>", unsafe_allow_html=True)
            back_to_login = st.button("Back To Login", key="back_to_login_btn_fgt")
            st.markdown("</div>", unsafe_allow_html=True)
            
            if back_to_login:
                st.session_state["auth_view"] = "login"
                st.rerun()
            if reset_clicked and user:
                success, msg = auth.reset_password_with_security_q(
                    forgot_username, forgot_answer, forgot_new_pass, forgot_confirm_pass
                )
                if success:
                    st.success(msg)
                    st.session_state["auth_view"] = "login"
                    st.rerun()
                else:
                    st.error(msg)
                    
    _render_footer()


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────

def render_sidebar() -> tuple[str, str, str]:
    """
    Renders the sidebar with multi-page navigation.
    """
    _init_session_state()

    with st.sidebar:
        # ── Branding ──────────────────────────────────────────────────────────
        st.image(
            "https://upload.wikimedia.org/wikipedia/commons/c/c3/Python-logo-notext.svg",
            width=55,
        )
        st.markdown(f"## 🐍 PyBuddy")
        st.caption(f"Welcome, **{st.session_state.get('user_name', 'Student')}**!")
        st.markdown(f"⚡ XP Earned: `{st.session_state.get('total_xp', 0)} XP`")
        st.markdown("---")

        # ── Page Navigation ───────────────────────────────────────────────────
        st.markdown(
            '<div style="text-transform: uppercase; color: #6B7280; font-family: \'Poppins\', sans-serif; font-weight: 600; font-size: 0.8rem; letter-spacing: 0.1em; margin-bottom: 0.5rem; margin-top: 1rem;">🧭 Navigation</div>',
            unsafe_allow_html=True
        )
        selected_page = st.radio(
            label="Go To Page",
            options=["🏠 Learning Buddy", "📊 Dashboard", "👤 Profile", "🚪 Logout"],
            index=0,
            label_visibility="collapsed"
        )
        st.markdown("---")

        # ── 📋 About Project ──────────────────────────────────────────────────
        with st.expander("📋 About Project", expanded=False):
            st.markdown(
                f"""
                <div style="line-height:2.0; font-size:0.88rem;">
                    <div class="about-row">
                        <span class="about-key">🐍 App</span>
                        <span class="about-value">PyBuddy</span>
                    </div>
                    <div class="about-row">
                        <span class="about-key">🔖 Version</span>
                        <span class="about-value">{APP_VERSION}</span>
                    </div>
                    <div class="about-row">
                        <span class="about-key">👩‍💻 Developer</span>
                        <span class="about-value">{APP_DEVELOPER}</span>
                    </div>
                    <div class="about-row">
                        <span class="about-key">🛠️ Framework</span>
                        <span class="about-value">{APP_FRAMEWORK}</span>
                    </div>
                    <div class="about-row">
                        <span class="about-key">🤖 AI Model</span>
                        <span class="about-value">{APP_AI_MODEL}</span>
                    </div>
                    <div class="about-row" style="border-bottom:none;">
                        <span class="about-key">🎯 Purpose</span>
                        <span class="about-value">{APP_PURPOSE}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("---")

        # ── settings and other widgets (only rendered when on Learning Buddy page) ──
        difficulty = "Beginner"
        topic_display = "None selected"
        
        if selected_page == "🏠 Learning Buddy":
            st.subheader("⚙️ Settings")
            difficulty = st.selectbox(
                label="Difficulty Level",
                options=DIFFICULTY_LEVELS,
                index=0,
                help="Adjusts how PyBuddy explains concepts to match your skill level.",
            )
            st.markdown("---")

            # ── 📊 Learning Progress ──
            st.subheader("📊 Session Progress")
            visited      = st.session_state.get("visited_topics", [])
            visited_count = len(visited)
            progress_pct  = visited_count / TOTAL_TOPICS

            st.progress(progress_pct)
            st.caption(f"**{visited_count} / {TOTAL_TOPICS}** topics explored")

            if visited_count > 0:
                st.caption("✅ " + "  ·  ".join(visited))
            st.markdown("---")

            # ── ⭐ Favorites ──
            st.subheader("⭐ Favorites")
            favorites = st.session_state.get("favorites", [])

            if favorites:
                for fav in favorites:
                    col_fav, col_del = st.columns([4, 1])
                    with col_fav:
                        st.caption(f"📌 {fav}")
                    with col_del:
                        if st.button("✕", key=f"del_fav_{fav}", help=f"Remove {fav}"):
                            st.session_state["favorites"].remove(fav)
                            st.rerun()
            else:
                st.caption("No favorites yet. Click ⭐ on any response to save it.")
            st.markdown("---")

            # ── 📌 Current Session ──
            st.subheader("📌 Current Session")
            topic_display    = st.session_state.get("selected_topic", None)
            activity_display = st.session_state.get("selected_activity", None)

            if topic_display:
                st.success(f"📚 **{topic_display}**")
            else:
                st.caption("No topic selected yet.")

            if activity_display:
                st.caption(f"🎯 {activity_display}")
            st.markdown("---")

            # ── 🗑️ Reset Progress ──
            if st.button("🗑️ Reset Progress", use_container_width=True):
                _clear_session()
                st.rerun()
            st.markdown("---")

        else:
            # Render simpler stats summary in sidebar for other pages
            visited = st.session_state.get("visited_topics", [])
            st.subheader("📈 Quick Stats")
            st.metric(label="Explored Topics", value=f"{len(visited)} / {TOTAL_TOPICS}")
            st.metric(label="Challenges Solved", value=st.session_state.get("challenges_completed", 0))
            st.markdown("---")

        # ── 🌗 Theme Toggle (always visible at sidebar bottom) ────────────────
        current_theme = st.session_state.get("theme", "Dark")
        toggle_label  = "☀️ Switch to Light" if current_theme == "Dark" else "🌙 Switch to Dark"
        toggle_help   = "Currently in Dark mode — click to switch" if current_theme == "Dark" else "Currently in Light mode — click to switch"
        if st.button(toggle_label, help=toggle_help, use_container_width=True, key="sidebar_theme_toggle"):
            st.session_state["theme"] = "Light" if current_theme == "Dark" else "Dark"
            st.rerun()

    return selected_page, difficulty, topic_display or "None selected"


# ─────────────────────────────────────────────────────────────────────────────
# MAIN CONTENT (LEARNING BUDDY)
# ─────────────────────────────────────────────────────────────────────────────

def render_main_content(difficulty: str) -> None:
    """
    Renders the main learning content screen.
    """
    # ── Hero ──────────────────────────────────────────────────────────────────
    st.markdown("# 🐍 PyBuddy Learning Hub")
    st.markdown(
        '<p class="hero-tagline">'
        "Learn Python step-by-step with interactive quizzes, AI lessons, and coding challenges."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # ── Topic & Activity Dropdowns ────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        topic = st.selectbox(
            label="📚 Select a Topic",
            options=TOPICS,
            help="Choose the Python concept you want to learn about.",
        )
        st.session_state["selected_topic"] = topic

    with col2:
        activity = st.selectbox(
            label="🎯 Select an Activity",
            options=ACTIVITIES,
            help="Choose what you want PyBuddy to do with this topic.",
        )
        st.session_state["selected_activity"] = activity

    # ── Coming Soon ───────────────────────────────────────────────────────────
    if activity not in IMPLEMENTED_ACTIVITIES:
        st.warning(f"⏳ **'{activity}'** is coming soon! All other activities are ready.")
        st.markdown("---")
        _render_response()
        _render_footer()
        return

    # ── Mini Coding Challenge — handled by dedicated module ───────────────────
    if activity == "Mini Coding Challenge":
        st.markdown("---")
        render_coding_challenge(topic, difficulty)
        _render_footer()
        return

    # ── Input Activities — text area ──────────────────────────────────────────
    user_answer = ""
    if activity in INPUT_ACTIVITIES:
        st.markdown(" ")

        if activity == "Evaluate My Answer":
            st.markdown("### ✍️ Write Your Answer")
            st.caption("Write your Python code below. PyBuddy will evaluate it and give you a score with feedback.")
            placeholder = "# Write your Python code here...\n\ndef my_function():\n    pass"

        elif activity == "AI Feedback Report":
            st.markdown("### 📋 Describe Your Performance")
            st.caption(
                "Tell PyBuddy how you did on the quiz or topic. "
                "Example: 'I answered 3/5 quiz questions correctly. "
                "I understood variables but struggled with scope.'"
            )
            placeholder = "Example: I got 3/5 on the quiz. I understand what a function is but I'm confused about return vs print..."

        elif activity == "Ask Anything":
            st.markdown("### 💬 Ask Your Question")
            st.caption(f"Type any question you have about **{topic}** in Python.")
            placeholder = f"Example: What is the difference between a list and a tuple? How do I use {topic} in real projects?"

        user_answer = st.text_area(
            label="Your Input",
            placeholder=placeholder,
            height=200,
            key="user_answer",
            label_visibility="collapsed",
        )

    st.markdown(" ")

    # ── Generate Button ───────────────────────────────────────────────────────
    button_label = (
        "🔍 Evaluate My Answer"   if activity == "Evaluate My Answer"
        else "📊 Generate Report" if activity == "AI Feedback Report"
        else "💬 Ask PyBuddy"     if activity == "Ask Anything"
        else "✨ Generate Response"
    )
    generate_clicked = st.button(
        label=button_label,
        type="primary",
        use_container_width=True,
        key="generate_resp_btn"
    )

    st.markdown("---")

    # ── Handle Click ──────────────────────────────────────────────────────────
    if generate_clicked:
        if activity in INPUT_ACTIVITIES and not user_answer.strip():
            st.warning("⚠️ Please write your answer in the text area before evaluating.")
        else:
            _handle_generate(topic, activity, difficulty, user_answer)

    # ── Render Response ───────────────────────────────────────────────────────
    _render_response()

    # ── Footer ────────────────────────────────────────────────────────────────
    _render_footer()


# ─────────────────────────────────────────────────────────────────────────────
# GENERATION HANDLER
# ─────────────────────────────────────────────────────────────────────────────

_SPINNER_MESSAGES: dict[str, str] = {
    "Explain Concept":       "📖 AI is preparing your lesson...",
    "Real-Life Example":     "🌍 AI is finding the perfect analogy...",
    "Code Example":          "💻 AI is writing your code example...",
    "Practice Question":     "📝 AI is crafting a challenge for you...",
    "Generate Quiz":         "🎯 AI is building your quiz...",
    "Evaluate My Answer":    "🔍 AI is evaluating your answer...",
    "Common Mistakes":       "⚠️ AI is finding common pitfalls...",
    "Interview Questions":   "💼 AI is preparing interview questions...",
    "Mini Coding Challenge": "🎮 AI is designing your challenge...",
    "AI Feedback Report":    "📊 AI is generating your performance report...",
    "Visual Learning":       "🎨 AI is drawing your visual diagram...",
}


def _handle_generate(
    topic: str, activity: str, difficulty: str, user_answer: str = ""
) -> None:
    """
    Builds prompt → shows spinner → calls AI → stores response.
    Also updates progress and syncs to SQLite.
    """
    prompt = get_prompt(topic, activity, difficulty, user_answer)

    if not prompt:
        st.error("Could not build a prompt for this activity. Please try again.")
        return

    spinner_msg = _SPINNER_MESSAGES.get(activity, "🤖 AI is preparing your lesson...")

    with st.spinner(spinner_msg):
        response = generate_response(prompt)

    # Clear active quiz state on generating a new quiz
    if activity == "Generate Quiz":
        if "active_quiz_questions" in st.session_state:
            del st.session_state["active_quiz_questions"]
        if "active_quiz_submitted" in st.session_state:
            del st.session_state["active_quiz_submitted"]

    # Store response
    st.session_state["response_text"]     = response
    st.session_state["response_label"]    = f"{activity} · {topic} · {difficulty}"
    st.session_state["response_activity"] = activity

    # Update Learning Progress
    visited: list = st.session_state.get("visited_topics", [])
    if topic not in visited:
        visited.append(topic)
        st.session_state["visited_topics"] = visited

    sync_user_state_to_db()
    st.success("✅ Response generated successfully!")


# ─────────────────────────────────────────────────────────────────────────────
# RESPONSE RENDERING & INTERACTIVE QUIZ
# ─────────────────────────────────────────────────────────────────────────────

_ACTIVITY_ICONS: dict[str, str] = {
    "Explain Concept":     "📖",
    "Real-Life Example":   "🌍",
    "Code Example":        "💻",
    "Practice Question":   "📝",
    "Generate Quiz":       "🎯",
    "Evaluate My Answer":  "✅",
    "Common Mistakes":     "⚠️",
    "Interview Questions": "💼",
}


def parse_quiz_text(text: str) -> list[dict]:
    """
    Parses an AI-generated quiz markdown response into structured lists.
    Format is defined in prompt_generate_quiz but AI can be unpredictable.
    """
    questions = []
    lines = text.split('\n')
    current_q = None
    reading_explanation = False

    import re
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Detect Question header: Q1, Question 1:, **Q1.** etc
        q_match = re.match(r'^(?:#+)?\s*(?:\*\*)?(?:Q|Question)\s*(\d+)[\.\:]?\s*(.*?)(?:\*\*)?$', stripped, re.IGNORECASE)
        if q_match:
            if current_q:
                questions.append(current_q)
            current_q = {
                "num": int(q_match.group(1)),
                "question": q_match.group(2).strip(),
                "options": {},
                "answer": "",
                "explanation": ""
            }
            reading_explanation = False
            continue

        if current_q:
            # Detect options A., B), - A., **A.**, etc.
            opt_match = re.match(r'^(?:-\s*)?(?:\*\*)?([A-D])[\.\)](?:\*\*)?\s*(.*)$', stripped, re.IGNORECASE)
            if opt_match:
                current_q["options"][opt_match.group(1).upper()] = opt_match.group(2).strip()
                continue

            # Detect Answer: Answer: B, **Answer:** B, Answer: **B**, etc.
            ans_match = re.search(r'Answer\s*(?:is)?\s*:\s*(?:\*\*)?\s*([A-D])(?:\*\*)?', stripped, re.IGNORECASE)
            if ans_match:
                current_q["answer"] = ans_match.group(1).upper()
                continue

            # Detect Explanation start
            if "Explanation" in stripped or "Explanation:" in stripped:
                reading_explanation = True
                explanation_content = re.sub(r'^.*Explanation:?\*?\*?\s*', '', stripped, flags=re.IGNORECASE).strip()
                if explanation_content:
                    current_q["explanation"] = explanation_content
                continue

            if reading_explanation:
                if stripped.startswith("---") or re.match(r'^(?:\*\*)?(?:Q|Question)', stripped, re.IGNORECASE):
                    reading_explanation = False
                else:
                    if current_q["explanation"]:
                        current_q["explanation"] += " " + stripped
                    else:
                        current_q["explanation"] = stripped
                    continue

    if current_q:
        questions.append(current_q)

    # Validate output structure
    valid_qs = []
    for q in questions:
        if q["question"] and len(q["options"]) >= 2 and q["answer"]:
            valid_qs.append(q)
    return valid_qs


def _render_response() -> None:
    """
    Renders standard AI markdown, code blocks, or custom interactive quizzes.
    """
    response = st.session_state.get("response_text")
    label    = st.session_state.get("response_label", "")
    activity = st.session_state.get("response_activity", "")
    topic    = st.session_state.get("selected_topic", "topic")

    if not response:
        _render_welcome_card()
        return

    icon = _ACTIVITY_ICONS.get(activity, "📝")
    st.subheader(f"{icon} {label}")
    st.markdown("---")

    # ── CUSTOM ACTION: INTERACTIVE QUIZ ───────────────────────────────────────
    if activity == "Generate Quiz":
        # Parse or load cached parsed quiz
        if "active_quiz_questions" not in st.session_state:
            parsed_questions = parse_quiz_text(response)
            st.session_state["active_quiz_questions"] = parsed_questions
            
        questions = st.session_state.get("active_quiz_questions", [])
        
        if len(questions) > 0:
            st.markdown("### 🎯 Take the Quiz")
            st.caption("Submit your answers below to verify your understanding. Good luck!")
            
            submitted = st.session_state.get("active_quiz_submitted", False)
            
            # Use form for quiz submission to avoid intermediate page reloads
            with st.form("interactive_quiz_form"):
                user_selections = {}
                for idx, q in enumerate(questions):
                    st.markdown(f"**Q{idx+1}. {q['question']}**")
                    options_keys = list(q['options'].keys())
                    options_labels = [f"{k}. {q['options'][k]}" for k in options_keys]
                    
                    # Selected radio option
                    selected = st.radio(
                        label=f"q_radio_{idx}",
                        options=options_labels,
                        index=0,
                        disabled=submitted,
                        label_visibility="collapsed"
                    )
                    # Extract option letter e.g., 'A'
                    user_selections[idx] = selected[0]
                
                if not submitted:
                    submit_clicked = st.form_submit_button("Submit Answers", type="primary")
                    if submit_clicked:
                        # Grade the quiz
                        score = 0
                        for idx, q in enumerate(questions):
                            if user_selections[idx] == q["answer"]:
                                score += 1
                        
                        st.session_state["active_quiz_submitted"] = True
                        st.session_state["active_quiz_score"] = score
                        st.session_state["active_quiz_user_answers"] = user_selections
                        
                        # Save score to stats
                        quiz_scores = st.session_state.get("quiz_scores", {})
                        best_score = quiz_scores.get(topic, 0)
                        quiz_scores[topic] = max(best_score, score)
                        st.session_state["quiz_scores"] = quiz_scores
                        
                        # Reward XP (5 XP per correct answer)
                        xp_earned = score * 5
                        st.session_state["total_xp"] = st.session_state.get("total_xp", 0) + xp_earned
                        
                        # Save to database
                        sync_user_state_to_db()
                        st.rerun()
            
            # Render feedback scorecard outside/after submission
            if submitted:
                score = st.session_state.get("active_quiz_score", 0)
                user_ans = st.session_state.get("active_quiz_user_answers", {})
                
                st.markdown("---")
                st.markdown(f"### 🏆 Quiz Result: `{score} / {len(questions)}`")
                st.progress(score / len(questions))
                
                xp_gained = score * 5
                st.info(f"⚡ Quiz completed! You earned **+{xp_gained} XP**.")
                
                # Review question responses
                for idx, q in enumerate(questions):
                    st.markdown(f"**Q{idx+1}. {q['question']}**")
                    ans_selected = user_ans.get(idx, "")
                    correct_ans = q["answer"]
                    
                    if ans_selected == correct_ans:
                        st.markdown(f"✅ **Your Answer:** `{ans_selected}` — *Correct!*")
                    else:
                        st.markdown(f"❌ **Your Answer:** `{ans_selected}` | **Correct:** `{correct_ans}`")
                    
                    st.markdown(f"💬 *Explanation:* {q['explanation']}")
                    st.markdown("---")
                
                if st.button("🔄 Retake Quiz", key="retake_quiz_btn"):
                    st.session_state["active_quiz_submitted"] = False
                    st.rerun()
            return
        
        # Fallback to default markdown viewer if parser returns empty lists
        st.warning("⚠️ Interactive parser could not parse quiz format. Showing plain text quiz instead.")

    # ── STANDARD MARKDOWN RESPONSE VIEWER ─────────────────────────────────────
    use_expander = activity in ("Interview Questions",)

    if use_expander:
        with st.expander(f"📄 View Full {activity}", expanded=True):
            _render_content_with_code(response)
    else:
        _render_content_with_code(response)

    st.markdown(" ")

    # ── Action Row ──
    col_fav, col_dl, col_raw = st.columns([1, 2, 2])

    with col_fav:
        favorites = st.session_state.get("favorites", [])
        is_fav    = topic in favorites
        fav_label = "⭐ Saved" if is_fav else "☆ Favorite"

        if st.button(fav_label, key="btn_favorite"):
            if is_fav:
                st.session_state["favorites"].remove(topic)
                st.toast(f"Removed **{topic}** from favorites.")
            else:
                st.session_state["favorites"].append(topic)
                st.toast(f"⭐ **{topic}** added to favorites!")
            sync_user_state_to_db()
            st.rerun()

    with col_dl:
        file_name   = f"pybuddy_{topic.lower().replace(' ', '_')}_{activity.lower().replace(' ', '_')}.txt"
        notes_text  = f"PyBuddy Notes\n{'='*50}\n"
        notes_text += f"Topic    : {topic}\n"
        notes_text += f"Activity : {activity}\n"
        notes_text += f"{'='*50}\n\n"
        notes_text += response

        st.download_button(
            label="📥 Download Notes",
            data=notes_text,
            file_name=file_name,
            mime="text/plain",
            use_container_width=True,
            key="dl_notes_btn"
        )

    # Raw Text Expander
    with st.expander("📋 View Raw Text"):
        st.text(response)


def _render_content_with_code(response: str) -> None:
    """
    Renders text and format code blocks cleanly.
    """
    parts = re.split(r"```(?:python)?(.*?)```", response, flags=re.DOTALL)

    for i, part in enumerate(parts):
        if i % 2 == 0:
            if part.strip():
                st.markdown(part)
        else:
            st.code(part.strip(), language="python")


def _render_welcome_card() -> None:
    """Welcome card shown before any response is generated."""
    robot_svg = """
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 24 24" fill="none" stroke="#56F0C7" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" class="robot-mascot">
<rect x="3" y="11" width="18" height="10" rx="2" fill="#161B2F" />
<circle cx="12" cy="5" r="2" fill="#1E243B" />
<path d="M12 7v4" />
<line x1="8" y1="16" x2="8" y2="16" stroke-width="3" class="robot-eye" stroke="#77D9FF"/>
<line x1="16" y1="16" x2="16" y2="16" stroke-width="3" class="robot-eye" stroke="#77D9FF"/>
<path d="M2 14h1" />
<path d="M21 14h1" />
<path d="M9 19h6" stroke="#7C6CFF" />
</svg>
    """

    st.markdown(
        f"""
<div class="ai-card fade-in" style="margin-top: 1rem; display: flex; align-items: center; gap: 2rem;">
<div style="flex: 0 0 100px; text-align: center;">
                {robot_svg}
</div>
<div style="flex: 1; background: #1E243B; border-radius: 16px; padding: 1.5rem; position: relative; border: 1px solid rgba(255,255,255,0.08);">
<div style="position: absolute; left: -10px; top: 40px; width: 0; height: 0; border-top: 10px solid transparent; border-bottom: 10px solid transparent; border-right: 10px solid #1E243B;"></div>
<h3 style="color: #56F0C7; margin-top: 0; margin-bottom: 0.2rem;">👋 Hello!</h3>
<p style="color: #FFFFFF; font-size: 1.05rem; margin-top: 0;">I'm PyBuddy, your AI Python Learning Assistant.</p>
<p style="color: #A8B0C7; margin-bottom: 0.5rem; font-size: 0.9rem;">I can help you:</p>
<ul style="color: #A8B0C7; margin-top: 0; font-size: 0.9rem; margin-bottom: 1.5rem;">
<li>Explain Python concepts</li>
<li>Give real-life examples</li>
<li>Generate code examples</li>
<li>Create quizzes</li>
<li>Evaluate your answers</li>
<li>Review your code</li>
<li>Help you prepare for interviews</li>
</ul>
<p style="color: #77D9FF; margin-bottom: 0; font-weight: 500; font-size: 0.95rem;">Choose a topic to begin your learning journey!</p>
    </div>
</div>
        """,
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────────────────
# DASHBOARD PAGE UI
# ─────────────────────────────────────────────────────────────────────────────

def render_dashboard_page() -> None:
    st.markdown("<h1 style='color: #FFFFFF;'>📊 Personalized Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #A8B0C7;'>Track your learning progress, quiz scores, and challenges completed.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    xp = st.session_state.get("total_xp", 0)
    current_level = (xp // 100) + 1
    xp_in_level = xp % 100
    level_progress = xp_in_level / 100.0
    
    badge_titles = {1: "Python Novice 🐍", 2: "Syntax Explorer 🔍", 3: "Logic Weaver 🕸️", 4: "Function Artisan 🛠️", 5: "Class Commander 👑", 6: "PyBuddy Legend 🌟"}
    badge_title = badge_titles.get(current_level, "Python Wizard 🧙‍♂️")
    
    st.markdown(
        f"""
<div class="ai-card fade-in" style="margin-bottom: 2rem; border-left: 4px solid #56F0C7;">
<h2 style="color: #FFFFFF; margin: 0; font-size: 1.8rem;">{st.session_state.get('full_name')}</h2>
<p style="color: #A8B0C7; margin-top: 0.2rem; margin-bottom: 1rem;">@{st.session_state.get('username')} &nbsp;|&nbsp; {st.session_state.get('email')}</p>
<div style="display: flex; align-items: center; gap: 15px; margin-top: 0.5rem;">
<span style="background: linear-gradient(90deg, #56F0C7, #62A8FF); color: #FFFFFF; padding: 4px 12px; border-radius: 8px; font-weight: 700; font-size: 0.9rem; box-shadow: 0 0 10px rgba(86,240,199,0.4);">
                    LEVEL {current_level}
                </span>
<span style="color: #FFFFFF; font-weight: 600;">{badge_title}</span>
    </div>
<div style="margin-top: 1.5rem;">
    <p style="color: #A8B0C7; margin-bottom: 8px; font-size: 0.85rem;">Progress to Level {current_level + 1} ({xp_in_level} / 100 XP)</p>
    <div style="width: 100%; background: rgba(255,255,255,0.05); border-radius: 99px; height: 8px; border: 1px solid rgba(255,255,255,0.05);">
        <div style="width: {level_progress * 100}%; background: linear-gradient(90deg, #56F0C7, #62A8FF); height: 100%; border-radius: 99px; box-shadow: 0 0 10px rgba(86,240,199,0.5);"></div>
        </div>
    </div>
</div>
        """,
        unsafe_allow_html=True
    )
    
    visited = st.session_state.get("visited_topics", [])
    completed_topics_count = len(visited)
    challenges_count = st.session_state.get("challenges_completed", 0)
    quiz_scores = st.session_state.get("quiz_scores", {})
    avg_display = f"{(sum(quiz_scores.values()) / len(quiz_scores)):.1f} / 5" if quiz_scores else "N/A"
        
    def metric_card(icon_svg, label, value, color):
        return f"""
<div class="ai-card-secondary fade-in" style="text-align: center; border-bottom: 3px solid {color}; height: 100%;">
<div style="display: flex; justify-content: center; margin-bottom: 12px;">{icon_svg}</div>
<div style="color: #FFFFFF; font-size: 1.6rem; font-weight: 700;">{value}</div>
<div style="color: #A8B0C7; font-size: 0.85rem; margin-top: 5px;">{label}</div>
</div>
        """
        
    icon_xp = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#56F0C7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>'
    icon_book = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#62A8FF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>'
    icon_target = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#7C6CFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle></svg>'
    icon_game = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#77D9FF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="12" x2="10" y2="12"></line><line x1="8" y1="10" x2="8" y2="14"></line><line x1="15" y1="13" x2="15.01" y2="13"></line><line x1="18" y1="11" x2="18.01" y2="11"></line><rect x="2" y="6" width="20" height="12" rx="2"></rect></svg>'

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.markdown(metric_card(icon_xp, "Total XP", f"{xp}", "#56F0C7"), unsafe_allow_html=True)
    with col2: st.markdown(metric_card(icon_book, "Topics", f"{completed_topics_count} / {TOTAL_TOPICS}", "#62A8FF"), unsafe_allow_html=True)
    with col3: st.markdown(metric_card(icon_target, "Avg Quiz", avg_display, "#7C6CFF"), unsafe_allow_html=True)
    with col4: st.markdown(metric_card(icon_game, "Challenges", challenges_count, "#77D9FF"), unsafe_allow_html=True)
    
    st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
    
    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("<h3 style='color: #FFFFFF; margin-bottom: 1rem;'>📚 Learning Checklist</h3>", unsafe_allow_html=True)
        for t in TOPICS:
            is_completed = t in visited
            icon_check = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#56F0C7" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>' if is_completed else '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#475569" stroke-width="2"><circle cx="12" cy="12" r="10"></circle></svg>'
            color = "#FFFFFF" if is_completed else "#A8B0C7"
            bg = "#161B2F" if is_completed else "transparent"
            border = "1px solid rgba(255,255,255,0.08)" if is_completed else "1px dashed rgba(255,255,255,0.05)"
            st.markdown(
                f"""
    <div class="fade-in" style="display: flex; align-items: center; gap: 12px; padding: 12px 16px; 
background: {bg}; border-radius: 12px; margin-bottom: 8px; border: {border};">
    <span>{icon_check}</span>
    <span style="color: {color}; font-weight: 500; font-size: 0.95rem;">{t}</span>
        </div>
                """, unsafe_allow_html=True
            )
            
    with col_right:
        st.markdown("<h3 style='color: #FFFFFF; margin-bottom: 1rem;'>🎯 Quiz Performance</h3>", unsafe_allow_html=True)
        if quiz_scores:
            table_rows = ""
            for topic_name, score in quiz_scores.items():
                status_color = "#56F0C7" if score >= 4 else "#77D9FF" if score >= 3 else "#7C6CFF"
                status_text = "Passed" if score >= 3 else "Review"
                table_rows += f"""
<tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
    <td style="padding: 14px; color: #FFFFFF; font-size: 0.95rem;">{topic_name}</td>
    <td style="padding: 14px; text-align: center; color: #FFFFFF; font-size: 0.95rem; font-weight: 500;">{score} / 5</td>
    <td style="padding: 14px; text-align: center; color: {status_color}; font-weight: 600; font-size: 0.9rem;">{status_text}</td>
                </tr>
                """
            st.markdown(
                f"""
        <div class="ai-card fade-in" style="padding: 10px 20px;">
        <table style="width: 100%; border-collapse: collapse;">
                        <thead>
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.1);">
                                <th style="padding: 14px; text-align: left; color: #A8B0C7; font-weight: 500; font-size: 0.85rem;">Topic</th>
                                <th style="padding: 14px; text-align: center; color: #A8B0C7; font-weight: 500; font-size: 0.85rem;">Best Score</th>
                                <th style="padding: 14px; text-align: center; color: #A8B0C7; font-weight: 500; font-size: 0.85rem;">Status</th>
                            </tr>
                        </thead>
                        <tbody>{table_rows}</tbody>
                    </table>
        </div>
                """, unsafe_allow_html=True
            )
        else:
            st.info("No quiz attempts recorded yet.")
            
    _render_footer()


# ─────────────────────────────────────────────────────────────────────────────
# PROFILE PAGE UI
# ─────────────────────────────────────────────────────────────────────────────

def render_profile_page() -> None:
    """
    Renders the User Profile management page.
    Allows profile update, password changes, and security question config.
    """
    st.markdown("# 👤 My Profile")
    st.markdown("Manage your personal details, secure credentials, and recovery setup.")
    st.markdown("---")
    
    col_left, col_right = st.columns(2)
    
    # ── Left Column: Update Personal Details ──
    with col_left:
        st.subheader("📋 Account Information")
        
        user_id = st.session_state["user_id"]
        
        # Load fresh record from database
        user = database.get_user_by_username(st.session_state["username"])
        
        with st.form("profile_update_form"):
            st.text_input("Username", value=user["username"], disabled=True)
            new_fullname = st.text_input("Full Name", value=user["full_name"])
            new_email = st.text_input("Email Address", value=user["email"])
            
            update_profile_btn = st.form_submit_button("Update Info", type="primary")
            if update_profile_btn:
                if not new_fullname.strip() or not new_email.strip():
                    st.error("Fields cannot be empty.")
                elif not auth.validate_email(new_email):
                    st.error("Please enter a valid email address.")
                else:
                    try:
                        database.update_user_profile(user_id, new_fullname, new_email)
                        st.session_state["full_name"] = new_fullname
                        st.session_state["email"] = new_email
                        st.success("Profile details updated successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error updating profile: {str(e)}")
                        
        st.markdown("---")
        
        # Security recovery questions configuration
        st.subheader("🔑 Password Recovery Setup")
        with st.form("profile_recovery_form"):
            questions_list = [
                "What was the name of your first pet?",
                "What was the name of your first school?",
                "In what city were you born?",
                "What is your favorite book?"
            ]
            
            current_q = user["security_question"]
            selected_q_idx = questions_list.index(current_q) if current_q in questions_list else 0
            
            new_q = st.selectbox("Security Question", options=questions_list, index=selected_q_idx)
            new_a = st.text_input("New Answer", type="password", placeholder="Leave blank to keep existing")
            
            update_recovery_btn = st.form_submit_button("Update Security Question")
            if update_recovery_btn:
                if not new_a.strip():
                    st.warning("Please provide a security question answer to update.")
                else:
                    ans_hash = auth.hash_security_answer(new_a)
                    database.update_security_question(user_id, new_q, ans_hash)
                    st.success("Password recovery configuration updated successfully!")
                    st.rerun()
                    
    # ── Right Column: Update Credentials ──
    with col_right:
        st.subheader("🛡️ Change Password")
        
        with st.form("password_change_form"):
            curr_pass = st.text_input("Current Password", type="password")
            new_pass = st.text_input("New Password (min. 6 characters)", type="password")
            confirm_pass = st.text_input("Confirm New Password", type="password")
            
            update_pass_btn = st.form_submit_button("Change Password", type="primary")
            if update_pass_btn:
                if not curr_pass or not new_pass or not confirm_pass:
                    st.error("All password fields are required.")
                elif not auth.verify_password(curr_pass, user["password_hash"]):
                    st.error("Incorrect current password.")
                elif len(new_pass) < 6:
                    st.error("New password must be at least 6 characters.")
                elif new_pass != confirm_pass:
                    st.error("New passwords do not match.")
                else:
                    new_hash = auth.hash_password(new_pass)
                    database.update_user_password(user_id, new_hash)
                    st.success("Password changed successfully!")
                    
    _render_footer()


# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────

def _render_footer() -> None:
    """Professional footer at the bottom of the page."""
    st.markdown(
        f"""
        <div class="footer">
            🤖 Powered by <strong style="color:#8B5CF6;">Groq AI</strong>
            &nbsp;·&nbsp;
            🛠️ Built with <strong style="color:#4F46E5;">Streamlit</strong>
            &nbsp;·&nbsp;
            👩‍💻 Developed by <strong style="color:#E2E8F0;">{APP_DEVELOPER}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )
