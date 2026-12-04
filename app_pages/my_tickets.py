"""Student page to privately track tickets, replies, bonafide status, and formal report."""

from __future__ import annotations

import streamlit as st

from backend import get_student_tickets_and_bonafides, mark_student_notifications_seen

api_key = st.session_state.get("api_key", "")
user = st.session_state.current_user
user_email = user["email"] if user else ""
user_name = user["display_name"] if user else ""
preferred_lang = st.session_state.get("preferred_language", "English")
if preferred_lang not in ("English", "Kannada", "Kanglish"):
    preferred_lang = "English"

st.caption(
    f"🔒 Private view for **{user_email}** — only your own tickets and certificate requests are visible here."
)

search = st.text_input(
    "🔍 Filter your tickets by code or keyword (optional)",
    placeholder="e.g., ESC-2026-001 or BON-2026-001",
    key="student_ticket_search",
).strip().lower()

data = get_student_tickets_and_bonafides(api_key)
# Student is viewing their replies/decisions now, so clear unread green banner on Helpdesk Chat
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

# Formal Student Report download in the user's preferred language
report_lang = st.radio(
    "🌐 Formal Report Language",
    ["English", "Kannada", "Kanglish"],
    index=["English", "Kannada", "Kanglish"].index(preferred_lang),
    horizontal=True,
    key="student_report_lang",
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
    for t in my_escalations:
        lines.append(
            f"[{t['ticket_code']}] {t['status']} | Q: {t['user_query']} | Reply: {t['staff_reply'] or 'Pending'}"
        )
    lines.append("\n--- Bonafide Requests ---")
    for b in my_bonafides:
        lines.append(
            f"[{b['request_code']}] {b['status']} ({b['language']}) | Purpose: {b['purpose']} | Cert: {b['certificate_code'] or 'N/A'}"
        )
    return "\n".join(lines) + "\n"


st.download_button(
    f"📥 Download Formal Report ({report_lang}) (.txt)",
    data=_build_formal_report(report_lang),
    file_name=f"student_helpdesk_report_{report_lang.lower()}.txt",
    mime="text/plain",
    icon=":material/download:",
)

st.subheader("🎫 1. My Escalated Questions & Staff Replies")

if not my_escalations:
    st.info(
        "No escalated tickets under your account yet. "
        "Questions forwarded from Helpdesk Chat will appear here."
    )
else:
    for ticket in my_escalations:
        is_resolved = ticket["status"] == "Resolved by Staff"
        with st.container(border=True):
            with st.container(horizontal=True):
                st.markdown(f"**{ticket['ticket_code']}** — {ticket['priority']}")
                if is_resolved:
                    st.badge("Status: Resolved by Staff", color="green", icon=":material/mark_email_read:")
                elif ticket["status"] == "Cleared by Staff":
                    st.badge("Status: Cleared by Staff", color="gray")
                else:
                    st.badge("Status: Pending Staff Review", color="orange", icon=":material/notifications:")

            st.write(f"**Your question:** {ticket['user_query']}")
            st.caption(f"Escalation reason: {ticket['reason']} | Created: {ticket['created_at']}")

            if is_resolved and ticket["staff_reply"]:
                st.success(
                    f"**Staff reply (updated {ticket['updated_at']})**\n\n{ticket['staff_reply']}",
                    icon="📩",
                )
            elif ticket["status"] == "Cleared by Staff":
                st.info("This ticket was reviewed and cleared by College Staff.", icon=":material/done:")
            else:
                st.info(
                    "Waiting for staff review. Once a staff member replies, their answer will appear here.",
                    icon=":material/inbox:",
                )

st.divider()
st.subheader("📜 2. My Bonafide Request Status")

if not my_bonafides:
    st.info("No bonafide certificate requests submitted under your account yet.")
else:
    for req in my_bonafides:
        status = req["status"]
        with st.container(border=True):
            with st.container(horizontal=True):
                st.markdown(f"**{req['request_code']}** — {req['student_name']} ({req['language']})")
                if status == "Approved":
                    st.badge("Status: Approved", color="green", icon=":material/verified:")
                elif status == "Rejected":
                    st.badge("Status: Rejected", color="red")
                else:
                    st.badge("Status: Pending", color="orange")

            st.write(f"Department: {req['department']} | Semester: {req['semester']} | Purpose: {req['purpose']}")
            if req["staff_remark"]:
                st.caption(f"Staff remark: {req['staff_remark']} | Reviewed: {req['reviewed_at']}")
            if status == "Approved" and req["certificate_code"]:
                st.success(
                    f"Certificate ready (`{req['certificate_code']}`). Open the **Bonafide Request** tab to download it.",
                    icon="📜",
                )
