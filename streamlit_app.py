"""Entry point for the Multilingual College Helpdesk full-stack Streamlit app."""

from __future__ import annotations

import uuid

import streamlit as st

from backend import ForbiddenError, authenticate_session, logout_account
from db import init_db
from i18n import LANG_CHOICES, get_app_language, t
from ui_components import render_profile_card

st.set_page_config(
    page_title="College Helpdesk (EN / KN)",
    page_icon="🏛️",
    layout="wide",
)

st.markdown(
    """
<style>
[data-testid="stAppViewContainer"] {
    font-size: 0.9rem;
}
[data-testid="stMainBlockContainer"],
.block-container {
    padding-top: 3.9rem !important;
    padding-bottom: 1.75rem !important;
}
[data-testid="stMainBlockContainer"] h1 {
    font-size: 1.42rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    padding-top: 0 !important;
    margin-bottom: 0.2rem !important;
}
[data-testid="stMainBlockContainer"] h2 {
    font-size: 1.16rem !important;
    font-weight: 650 !important;
    line-height: 1.3 !important;
}
[data-testid="stMainBlockContainer"] h3,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    font-size: 1.02rem !important;
    font-weight: 600 !important;
    line-height: 1.3 !important;
}
[data-testid="stMainBlockContainer"] p,
[data-testid="stMainBlockContainer"] li,
[data-testid="stMainBlockContainer"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
header nav a,
header nav span {
    font-size: 0.88rem !important;
}
[data-testid="stCaptionContainer"] p {
    font-size: 0.8rem !important;
}
[data-testid="stMainBlockContainer"] input,
[data-testid="stMainBlockContainer"] textarea,
[data-testid="stMainBlockContainer"] button p,
[data-testid="stSidebar"] button p {
    font-size: 0.87rem !important;
}
.st-key-lang_selector {
    width: 132px !important;
    max-width: 132px !important;
    min-width: 132px !important;
    margin-left: auto !important;
    margin-top: 0 !important;
}
.st-key-lang_selector [data-baseweb="select"] > div {
    min-height: 30px !important;
    height: 30px !important;
    padding: 0 8px !important;
    font-size: 0.82rem !important;
    border-radius: 0.4rem !important;
}
.st-key-lang_selector [data-baseweb="select"] span {
    font-size: 0.82rem !important;
}
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"],
.stDeployButton,
#MainMenu {
    display: none !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# Initialize SQLite tables & migrations once per run
init_db()

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = f"SES-{uuid.uuid4().hex[:8].upper()}"
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "preferred_language" not in st.session_state:
    st.session_state.preferred_language = "English"
if "gemini_api_key" not in st.session_state:
    st.session_state.gemini_api_key = ""
if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "current_user" not in st.session_state:
    st.session_state.current_user = None


def _sign_out() -> None:
    logout_account(st.session_state.get("api_key", ""))
    st.session_state.api_key = ""
    st.session_state.current_user = None
    st.session_state.chat_messages = []
    st.session_state.pop("login_feedback", None)


def _sync_sidebar_lang() -> None:
    chosen = st.session_state.get("lang_selector", "English")
    st.session_state.preferred_language = chosen
    st.session_state["chat_reply_lang"] = chosen
    st.session_state["bon_lang"] = chosen
    st.session_state["cert_download_lang"] = chosen
    st.session_state["student_report_lang"] = chosen


# Verify active session token against backend SQLite store
user = None
if st.session_state.api_key:
    try:
        user = authenticate_session(st.session_state.api_key)
        st.session_state.current_user = user
    except ForbiddenError:
        st.session_state.api_key = ""
        st.session_state.current_user = None
        user = None

active_lang = get_app_language()

if user is not None:
    with st.sidebar:
        st.subheader(t("sidebar_profile", active_lang))
        render_profile_card(user)
        st.button(
            t("sign_out", active_lang),
            icon=":material/logout:",
            width="stretch",
            key="sign_out_btn",
            on_click=_sign_out,
        )

        if user["role"] == "Student":
            with st.expander(t("optional_ai_key", active_lang), expanded=False):
                st.session_state.gemini_api_key = st.text_input(
                    t("gemini_key_label", active_lang),
                    value=st.session_state.gemini_api_key,
                    type="password",
                    placeholder=t("gemini_key_ph", active_lang),
                    key="gemini_key_input",
                )

if user is None:
    pages = [
        st.Page(
            "app_pages/student_login.py",
            title=t("nav_student_login", active_lang),
            icon="🎓",
            default=True,
        ),
        st.Page(
            "app_pages/staff_login.py",
            title=t("nav_staff_login", active_lang),
            icon="🛡️",
        ),
    ]
elif user["role"] == "Staff":
    pages = [
        st.Page(
            "app_pages/staff_desk.py",
            title=t("nav_staff_desk", active_lang),
            icon="🛡️",
            default=True,
        ),
        st.Page(
            "app_pages/history_audit.py",
            title=t("nav_history_audit", active_lang),
            icon="🔍",
        ),
        st.Page(
            "app_pages/approved_faqs.py",
            title=t("nav_approved_faqs", active_lang),
            icon="📚",
        ),
    ]
else:
    pages = [
        st.Page(
            "app_pages/helpdesk_chat.py",
            title=t("nav_helpdesk_chat", active_lang),
            icon="💬",
            default=True,
        ),
        st.Page(
            "app_pages/bonafide_workflow.py",
            title=t("nav_bonafide", active_lang),
            icon="📜",
        ),
        st.Page(
            "app_pages/my_tickets.py",
            title=t("nav_my_tickets", active_lang),
            icon="📋",
        ),
        st.Page(
            "app_pages/approved_faqs.py",
            title=t("nav_approved_faqs", active_lang),
            icon="📚",
        ),
    ]

page = st.navigation(pages, position="top")

if st.session_state.pop("just_registered", False) and user is not None:
    st.success(
        f"**{user['display_name']}** — {t('welcome_registered', active_lang)}",
        icon="✅",
    )

def _render_top_lang_dropdown() -> None:
    if "lang_selector" not in st.session_state:
        st.session_state.lang_selector = get_app_language()
    st.selectbox(
        t("sidebar_lang_label", active_lang),
        LANG_CHOICES,
        format_func=lambda opt: f"🌐 {opt}",
        label_visibility="collapsed",
        key="lang_selector",
        on_change=_sync_sidebar_lang,
    )


if user is not None:
    title_col, lang_col = st.columns([6.0, 1.2], vertical_alignment="center")
    with title_col:
        title_prefix = f"{page.icon} " if page.icon else ""
        st.title(f"{title_prefix}{page.title}")
    with lang_col:
        _render_top_lang_dropdown()
else:
    _, lang_col = st.columns([6.0, 1.2])
    with lang_col:
        _render_top_lang_dropdown()
page.run()
