"""Entry point for the Multilingual College Helpdesk full-stack Streamlit app."""

from __future__ import annotations

import uuid

import streamlit as st

from backend import ForbiddenError, authenticate_session, logout_account
from db import init_db
from ui_components import render_profile_card

st.set_page_config(
    page_title="College Helpdesk (EN / KN)",
    page_icon="🏛️",
    layout="wide",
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
if "smtp_config" not in st.session_state:
    st.session_state.smtp_config = {"host": "smtp.gmail.com", "port": "587", "user": "", "password": ""}


def _sign_out() -> None:
    logout_account(st.session_state.get("api_key", ""))
    st.session_state.api_key = ""
    st.session_state.current_user = None
    st.session_state.chat_messages = []
    st.session_state.pop("login_feedback", None)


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

if user is not None:
    with st.sidebar:
        st.subheader("👤 Account Profile")
        render_profile_card(user)
        st.button(
            "Sign out",
            icon=":material/logout:",
            width="stretch",
            key="sign_out_btn",
            on_click=_sign_out,
        )
        st.divider()

        st.subheader("⚙️ Formal Report & Certificate Language")
        lang_options = ["English", "Kannada", "Kanglish"]
        lang_idx = (
            lang_options.index(st.session_state.preferred_language)
            if st.session_state.preferred_language in lang_options
            else 0
        )
        st.session_state.preferred_language = st.radio(
            "🌐 Preferred language (Certificates & Reports)",
            lang_options,
            index=lang_idx,
            horizontal=True,
            key="lang_selector",
        )

        if user["role"] == "Student":
            with st.expander("🔑 Optional AI Key", expanded=False):
                st.session_state.gemini_api_key = st.text_input(
                    "Gemini API key (optional)",
                    value=st.session_state.gemini_api_key,
                    type="password",
                    placeholder="Leave blank for built-in FAQ matcher",
                    help="Optional. Used only for grounded FAQ matching.",
                    key="gemini_key_input",
                )
        else:
            with st.expander("📧 Email Notification Settings (SMTP)", expanded=False):
                st.caption("Optional: configure SMTP (e.g., Gmail App Password) to send live emails to students.")
                smtp_cfg = st.session_state.smtp_config
                smtp_cfg["host"] = st.text_input("SMTP Host", value=smtp_cfg.get("host", "smtp.gmail.com"), key="smtp_host_in")
                smtp_cfg["port"] = st.text_input("SMTP Port", value=smtp_cfg.get("port", "587"), key="smtp_port_in")
                smtp_cfg["user"] = st.text_input("Sender Email", value=smtp_cfg.get("user", ""), placeholder="college.helpdesk@gmail.com", key="smtp_user_in")
                smtp_cfg["password"] = st.text_input("App Password", value=smtp_cfg.get("password", ""), type="password", key="smtp_pass_in")

if user is None:
    pages = [
        st.Page(
            "app_pages/student_login.py",
            title="Student Login",
            icon="🎓",
            default=True,
        ),
        st.Page(
            "app_pages/staff_login.py",
            title="Staff Login",
            icon="🛡️",
        ),
    ]
elif user["role"] == "Staff":
    pages = [
        st.Page(
            "app_pages/staff_desk.py",
            title="Staff Desk",
            icon="🛡️",
            default=True,
        ),
        st.Page(
            "app_pages/history_audit.py",
            title="History & Audit",
            icon="🔍",
        ),
        st.Page(
            "app_pages/approved_faqs.py",
            title="Approved FAQs",
            icon="📚",
        ),
    ]
else:
    pages = [
        st.Page(
            "app_pages/helpdesk_chat.py",
            title="Helpdesk Chat",
            icon="💬",
            default=True,
        ),
        st.Page(
            "app_pages/bonafide_workflow.py",
            title="Bonafide Request",
            icon="📜",
        ),
        st.Page(
            "app_pages/my_tickets.py",
            title="My Tickets & Replies",
            icon="📋",
        ),
        st.Page(
            "app_pages/approved_faqs.py",
            title="Approved FAQs",
            icon="📚",
        ),
    ]

page = st.navigation(pages, position="top")

if st.session_state.pop("just_registered", False) and user is not None:
    st.success(
        f"**Welcome, {user['display_name']}!**\n\n"
        "Your private account has been created and connected with a unique encrypted session key.",
        icon="✅",
    )

if page.url_path not in ("student_login", "student_register", "staff_login", "staff_register"):
    title_prefix = f"{page.icon} " if page.icon else ""
    st.title(f"{title_prefix}{page.title}")
page.run()
