"""Student page to privately track tickets, replies, bonafide status, and formal report."""

from __future__ import annotations

import streamlit as st

from backend import get_student_tickets_and_bonafides, mark_student_notifications_seen
from i18n import LANG_CHOICES, get_app_language, t

api_key = st.session_state.get("api_key", "")
user = st.session_state.current_user
user_email = user["email"] if user else ""
user_name = user["display_name"] if user else ""


def _sync_report_lang() -> None:
    chosen = st.session_state.get("student_report_lang", "English")
    st.session_state.preferred_language = chosen
    st.session_state["lang_selector"] = chosen
    st.session_state["chat_reply_lang"] = chosen
    st.session_state["bon_lang"] = chosen
    st.session_state["cert_download_lang"] = chosen


active_lang = get_app_language()

st.caption(t("tickets_caption", active_lang, email=user_email))

search = st.text_input(
    t("tickets_filter", active_lang),
    placeholder=t("tickets_filter_ph", active_lang),
    key="student_ticket_search",
).strip().lower()

data = get_student_tickets_and_bonafides(api_key)
mark_student_notifications_seen(api_key)
my_escalations = data["escalations"]
my_bonafides = data["bonafides"]

if search:
    my_escalations = [
        e
        for e in my_escalations
        if search in e["ticket_code"].lower() or search in e["user_query"].lower()
    ]
    my_bonafides = [
        b
        for b in my_bonafides
        if search in b["request_code"].lower() or search in b["purpose"].lower()
    ]

report_lang = st.radio(
    t("tickets_report_lang", active_lang),
    LANG_CHOICES,
    index=LANG_CHOICES.index(active_lang) if active_lang in LANG_CHOICES else 0,
    horizontal=True,
    key="student_report_lang",
    on_change=_sync_report_lang,
)


def _build_formal_report(lang: str) -> str:
    if lang == "Kannada":
        header = (
            "========================================================\n"
            "          ವಿದ್ಯಾರ್ಥಿ ಸಹಾಯವಾಣಿ ಅಧಿಕೃತ ವರದಿ              \n"
            "========================================================\n"
            f"ವಿದ್ಯಾರ್ಥಿ : {user_name} ({user_email})\n"
            f"ಒಟ್ಟು ಟಿಕೆಟ್‌ಗಳು : {len(my_escalations)} | ಬೋನಾಫೈಡ್ ಅರ್ಜಿಗಳು : {len(my_bonafides)}\n\n"
        )
    elif lang == "Kanglish":
        header = (
            "========================================================\n"
            "         STUDENT HELPDESK FORMAL REPORT (KANGLISH)      \n"
            "========================================================\n"
            f"Student : {user_name} ({user_email})\n"
            f"Total Tickets : {len(my_escalations)} | Bonafide Requests : {len(my_bonafides)}\n\n"
        )
    else:
        header = (
            "========================================================\n"
            "            COLLEGE HELPDESK FORMAL STUDENT REPORT      \n"
            "========================================================\n"
            f"Student : {user_name} ({user_email})\n"
            f"Total Tickets : {len(my_escalations)} | Bonafide Requests : {len(my_bonafides)}\n\n"
        )

    lines = [header, "--- Escalated Tickets ---"]
    for item in my_escalations:
        lines.append(
            f"[{item['ticket_code']}] {item['status']} | Q: {item['user_query']} | Reply: {item['staff_reply'] or 'Pending'}"
        )
    lines.append("\n--- Bonafide Requests ---")
    for b in my_bonafides:
        lines.append(
            f"[{b['request_code']}] {b['status']} ({b['language']}) | Purpose: {b['purpose']} | Cert: {b['certificate_code'] or 'N/A'}"
        )
    return "\n".join(lines) + "\n"


st.download_button(
    t("tickets_download_report", active_lang, lang=report_lang),
    data=_build_formal_report(report_lang),
    file_name=f"student_helpdesk_report_{report_lang.lower()}.txt",
    mime="text/plain",
    icon=":material/download:",
)

st.subheader(t("tickets_sec1", active_lang))

if not my_escalations:
    st.info(t("tickets_none", active_lang))
else:
    for ticket in my_escalations:
        is_resolved = ticket["status"] == "Resolved by Staff"
        with st.container(border=True):
            with st.container(horizontal=True):
                st.markdown(f"**{ticket['ticket_code']}** — {ticket['priority']}")
                if is_resolved:
                    st.badge(t("status_resolved", active_lang), color="green", icon=":material/mark_email_read:")
                elif ticket["status"] == "Cleared by Staff":
                    st.badge(t("status_cleared", active_lang), color="gray")
                else:
                    st.badge(t("status_pending_review", active_lang), color="orange", icon=":material/notifications:")

            st.write(f"**{t('tickets_your_q', active_lang)}:** {ticket['user_query']}")
            st.caption(f"{ticket['reason']} | {ticket['created_at']}")

            if is_resolved and ticket["staff_reply"]:
                st.success(
                    f"**{t('staff_reply_hdr', active_lang)} ({ticket['updated_at']})**\n\n{ticket['staff_reply']}",
                    icon="📩",
                )
            elif ticket["status"] == "Cleared by Staff":
                st.info(t("tickets_cleared_info", active_lang), icon=":material/done:")
            else:
                st.info(t("tickets_waiting", active_lang), icon=":material/inbox:")

st.divider()
st.subheader(t("tickets_sec2", active_lang))

if not my_bonafides:
    st.info(t("tickets_no_bon", active_lang))
else:
    for req in my_bonafides:
        status = req["status"]
        with st.container(border=True):
            with st.container(horizontal=True):
                st.markdown(f"**{req['request_code']}** — {req['student_name']} ({req['language']})")
                if status == "Approved":
                    st.badge(t("status_approved", active_lang), color="green", icon=":material/verified:")
                elif status == "Rejected":
                    st.badge(t("status_rejected", active_lang), color="red")
                else:
                    st.badge(t("status_pending", active_lang), color="orange")

            st.write(f"{t('col_department', active_lang)}: {req['department']} | {t('col_semester', active_lang)}: {req['semester']} | {t('col_purpose', active_lang)}: {req['purpose']}")
            if req["staff_remark"]:
                st.caption(f"{req['staff_remark']} | {req['reviewed_at']}")
            if status == "Approved" and req["certificate_code"]:
                st.success(f"`{req['certificate_code']}`", icon="📜")
