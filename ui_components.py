"""Shared formal UI components, SVG profile avatars, and auth portal views."""

from __future__ import annotations

import html

import streamlit as st

from backend import AuthError, ForbiddenError, login_account, register_account
from i18n import LANG_CHOICES, get_app_language, t


def _avatar_svg(role: str, size: int = 56) -> str:
    """Return an inline SVG formal profile avatar for Student or Staff."""
    if role == "Staff":
        bg = "#EEF2FF"
        ring = "#3730A3"
        inner = (
            '<circle cx="32" cy="23" r="9.5" fill="#1E3A8A"/>'
            '<path d="M16 51c0-9 7.2-15 16-15s16 6 16 15" fill="#1E3A8A"/>'
            '<path d="M29 36l3 10 3-10z" fill="#EEF2FF"/>'
            '<rect x="42" y="40" width="14" height="14" rx="7" fill="#3730A3" stroke="#FFFFFF" stroke-width="2"/>'
            '<path d="M46.5 47l1.8 1.8 3.4-3.6" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    else:
        bg = "#EFF6FF"
        ring = "#1D4ED8"
        inner = (
            '<path d="M16 19l16-6.5L48 19 32 25.5 16 19z" fill="#1D4ED8"/>'
            '<path d="M22 22v5c0 2.5 4.5 4.5 10 4.5s10-2 10-4.5v-5" fill="#1E40AF"/>'
            '<circle cx="32" cy="30" r="7.5" fill="#1E3A8A"/>'
            '<path d="M17 52c0-7.8 6.7-13 15-13s15 5.2 15 13" fill="#1D4ED8"/>'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 64 64" role="img" aria-label="{html.escape(role)} profile avatar" '
        f'style="flex-shrink:0;border-radius:14px;background:{bg};border:2px solid {ring};">'
        f'<rect width="64" height="64" rx="12" fill="{bg}"/>'
        f"{inner}"
        "</svg>"
    )


def render_profile_card(user: dict) -> None:
    """Render a formal sidebar profile card with profile image, role badge, email, and dept."""
    role = user.get("role", "Student")
    display_name = html.escape(str(user.get("display_name", "User")))
    email = html.escape(str(user.get("email", "")))
    department = html.escape(str(user.get("department", "General")))
    role_emoji = "🛡️" if role == "Staff" else "🎓"
    role_label = t("role_staff" if role == "Staff" else "role_student")
    private_label = html.escape(t("private_session"))
    badge_bg = "#E0E7FF" if role == "Staff" else "#DBEAFE"
    badge_fg = "#312E81" if role == "Staff" else "#1E3A8A"
    svg = _avatar_svg(role, size=54)

    card_html = (
        '<div style="display:flex;align-items:center;gap:12px;padding:12px;'
        'border-radius:12px;border:1px solid #CBD5E1;background:#FFFFFF;margin-bottom:10px;">'
        f"{svg}"
        '<div style="min-width:0;flex:1;">'
        f'<div style="font-weight:700;font-size:0.98rem;color:#0F172A;line-height:1.25;'
        f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{display_name}</div>'
        f'<div style="margin-top:4px;display:inline-block;padding:2px 8px;border-radius:999px;'
        f'font-size:0.74rem;font-weight:600;background:{badge_bg};color:{badge_fg};">'
        f"{role_emoji} {html.escape(role_label)}</div>"
        f'<div style="margin-top:5px;font-size:0.78rem;color:#475569;'
        f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">📧 {email}</div>'
        f'<div style="margin-top:2px;font-size:0.78rem;color:#475569;">🏛️ {department}</div>'
        f'<div style="margin-top:4px;font-size:0.72rem;color:#059669;font-weight:600;">{private_label}</div>'
        "</div>"
        "</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)


def _render_compact_auth_heading(role: str, heading: str, subtitle: str) -> None:
    svg = _avatar_svg(role, size=48)
    st.markdown(
        '<div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">'
        f"{svg}"
        "<div>"
        f'<div style="font-size:1.35rem;font-weight:700;color:#0F172A;line-height:1.2;">{html.escape(heading)}</div>'
        f'<div style="font-size:0.86rem;color:#64748B;margin-top:2px;">{html.escape(subtitle)}</div>'
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def _render_auth_feedback() -> None:
    if feedback := st.session_state.pop("login_feedback", None):
        kind, msg, fb_icon = feedback
        if kind == "warning":
            st.warning(msg, icon=fb_icon)
        else:
            st.error(msg, icon=fb_icon)


def _do_login(role: str, email_key: str, pw_key: str) -> None:
    email = str(st.session_state.get(email_key, ""))
    pw = str(st.session_state.get(pw_key, ""))
    try:
        user, api_key = login_account(
            username_or_email=email,
            password=pw,
            expected_role=role,
        )
    except ForbiddenError as exc:
        st.session_state["login_feedback"] = ("warning", str(exc), "🔀")
        return
    except AuthError as exc:
        st.session_state["login_feedback"] = ("error", str(exc), "⚠️")
        return

    st.session_state.current_user = user
    st.session_state.api_key = api_key
    st.session_state.chat_messages = []
    st.session_state.pop("login_feedback", None)
    st.session_state.pop(f"{role.lower()}_auth_mode", None)


def _do_register(
    role: str,
    name_key: str,
    email_key: str,
    dept_key: str,
    pw_key: str,
    confirm_key: str,
) -> None:
    name = str(st.session_state.get(name_key, ""))
    email = str(st.session_state.get(email_key, ""))
    dept = str(st.session_state.get(dept_key, "General"))
    pw = str(st.session_state.get(pw_key, ""))
    confirm = str(st.session_state.get(confirm_key, ""))
    try:
        user, api_key = register_account(
            display_name=name,
            username_or_email=email,
            password=pw,
            confirm_password=confirm,
            role=role,
            department=dept,
        )
    except AuthError as exc:
        st.session_state["login_feedback"] = ("error", str(exc), "⚠️")
        return

    st.session_state.current_user = user
    st.session_state.api_key = api_key
    st.session_state.just_registered = True
    st.session_state.chat_messages = []
    st.session_state.pop("login_feedback", None)
    st.session_state.pop(f"{role.lower()}_auth_mode", None)


def _switch_auth_mode(mode_key: str, target_mode: str) -> None:
    st.session_state[mode_key] = target_mode
    st.session_state.pop("login_feedback", None)


def _sync_auth_lang() -> None:
    chosen = st.session_state.get("auth_lang_picker", "English")
    st.session_state.preferred_language = chosen
    st.session_state["lang_selector"] = chosen
    st.session_state["chat_reply_lang"] = chosen


def render_role_auth_portal(
    *,
    role: str,
    departments: list[str],
    email_placeholder: str,
    name_placeholder: str,
) -> None:
    """Show ONLY Login first; clicking the bottom Register button opens the Register page."""
    prefix = role.lower()
    mode_key = f"{prefix}_auth_mode"
    if mode_key not in st.session_state:
        st.session_state[mode_key] = "login"

    active_lang = get_app_language()
    role_label = t("role_staff" if role == "Staff" else "role_student", active_lang)
    role_emoji = "🛡️" if role == "Staff" else "🎓"
    reg_emoji = "📋" if role == "Staff" else "📝"

    _, center, _ = st.columns([1, 2.4, 1])
    with center:
        st.radio(
            "🌐",
            LANG_CHOICES,
            index=LANG_CHOICES.index(active_lang) if active_lang in LANG_CHOICES else 0,
            horizontal=True,
            label_visibility="collapsed",
            key="auth_lang_picker",
            on_change=_sync_auth_lang,
        )
        if st.session_state[mode_key] == "login":
            _render_compact_auth_heading(
                role,
                f"{role_emoji} {t('nav_staff_login' if role == 'Staff' else 'nav_student_login', active_lang)}",
                t("auth_login_sub", active_lang, role=role_label),
            )
            _render_auth_feedback()

            email_key = f"{prefix}_login_email"
            pw_key = f"{prefix}_login_password"
            with st.form(f"{prefix}_login_form", border=True):
                st.text_input(
                    t("auth_email", active_lang),
                    placeholder=email_placeholder,
                    key=email_key,
                )
                st.text_input(
                    t("auth_pw", active_lang),
                    type="password",
                    placeholder=t("auth_pw_ph", active_lang),
                    key=pw_key,
                )
                st.form_submit_button(
                    t("auth_signin_btn", active_lang, role=role_label),
                    key=f"{prefix}_submit_login_btn",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                    on_click=_do_login,
                    args=(role, email_key, pw_key),
                )

            st.button(
                f"{reg_emoji} {t('auth_go_reg', active_lang, role=role_label)}",
                key=f"{prefix}_go_register_btn",
                width="stretch",
                on_click=_switch_auth_mode,
                args=(mode_key, "register"),
            )
        else:
            _render_compact_auth_heading(
                role,
                f"{reg_emoji} {t('auth_reg_title', active_lang, role=role_label)}",
                t("auth_reg_sub", active_lang, role=role_label),
            )
            _render_auth_feedback()

            reg_name_key = f"{prefix}_signup_name"
            reg_email_key = f"{prefix}_signup_email"
            reg_dept_key = f"{prefix}_signup_dept"
            reg_pw_key = f"{prefix}_signup_password"
            reg_confirm_key = f"{prefix}_signup_confirm_password"

            with st.form(f"{prefix}_signup_form", border=True):
                st.text_input(
                    t("auth_fullname", active_lang, role=role_label),
                    placeholder=name_placeholder,
                    key=reg_name_key,
                )
                c1, c2 = st.columns(2)
                with c1:
                    st.text_input(
                        t("auth_email", active_lang),
                        placeholder=email_placeholder,
                        key=reg_email_key,
                    )
                with c2:
                    st.selectbox(
                        t("auth_dept", active_lang),
                        departments,
                        key=reg_dept_key,
                    )
                p1, p2 = st.columns(2)
                with p1:
                    st.text_input(
                        t("auth_pw_min", active_lang),
                        type="password",
                        placeholder=t("auth_pw_ph", active_lang),
                        key=reg_pw_key,
                    )
                with p2:
                    st.text_input(
                        t("auth_pw_confirm", active_lang),
                        type="password",
                        placeholder=t("auth_pw_ph", active_lang),
                        key=reg_confirm_key,
                    )
                st.form_submit_button(
                    t("auth_reg_submit", active_lang),
                    key=f"{prefix}_submit_signup_btn",
                    type="primary",
                    icon=":material/person_add:",
                    width="stretch",
                    on_click=_do_register,
                    args=(
                        role,
                        reg_name_key,
                        reg_email_key,
                        reg_dept_key,
                        reg_pw_key,
                        reg_confirm_key,
                    ),
                )

            st.button(
                t("auth_back_login", active_lang),
                key=f"{prefix}_go_login_btn",
                width="stretch",
                on_click=_switch_auth_mode,
                args=(mode_key, "login"),
            )


def render_role_login_page(
    *,
    role: str,
    email_placeholder: str,
    register_page_path: str = "",
) -> None:
    """Backward-compatible helper delegating to render_role_auth_portal."""
    departments = (
        [
            "Administration",
            "Examination Cell",
            "Student Welfare",
            "Library",
            "Computer Science",
            "Electronics",
            "Mechanical",
            "Civil",
            "Commerce",
        ]
        if role == "Staff"
        else ["Computer Science", "Electronics", "Mechanical", "Civil", "Commerce"]
    )
    render_role_auth_portal(
        role=role,
        departments=departments,
        email_placeholder=email_placeholder,
        name_placeholder="e.g., Dr. Ramesh Rao" if role == "Staff" else "e.g., Kiran Kumar",
    )
