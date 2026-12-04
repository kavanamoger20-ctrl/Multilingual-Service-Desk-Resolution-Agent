"""Staff-only conversation history, escalation archive, and immutable audit trail."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import get_staff_history_and_audit

api_key = st.session_state.get("api_key", "")

st.caption(
    "Database history (PII-masked): all student questions, answered/cleared escalations, "
    "and audit events remain stored here even after removal from the active Staff Desk."
)

data = get_staff_history_and_audit(api_key)
conversations = data["conversations"]
escalations = data["escalations"]
email_notifications = data["email_notifications"]
audit_logs = data["audit_logs"]

st.subheader("💬 Student Conversation History (PII-Masked)")

if not conversations:
    st.info("No conversations recorded yet.")
else:
    conv_df = pd.DataFrame(conversations)
    lang_filter = st.radio(
        "🌐 Filter by language",
        ["All", "English", "Kannada", "Kanglish"],
        index=0,
        horizontal=True,
        key="history_lang_filter",
    )

    filtered = (
        conv_df
        if lang_filter == "All"
        else conv_df[conv_df["language"] == lang_filter]
    )
    display_cols = [
        "id",
        "student_name",
        "student_email",
        "department",
        "language",
        "user_query",
        "bot_answer",
        "source_id",
        "confidence_label",
        "confidence_score",
        "escalated",
        "engine_used",
        "created_at",
    ]
    st.dataframe(filtered[display_cols], hide_index=True)
    st.download_button(
        "Download conversation history (.csv)",
        data=filtered[display_cols].to_csv(index=False),
        file_name="conversation_history.csv",
        mime="text/csv",
        icon=":material/download:",
    )

st.divider()
st.subheader("📋 Escalation History (Pending, Resolved & Cleared)")

if not escalations:
    st.info("No escalation records yet.")
else:
    esc_hist_df = pd.DataFrame(escalations)[
        [
            "ticket_code",
            "student_name",
            "student_email",
            "department",
            "priority",
            "language",
            "user_query",
            "status",
            "staff_reply",
            "reviewed_by",
            "created_at",
            "updated_at",
        ]
    ]
    st.dataframe(esc_hist_df, hide_index=True)

st.divider()
st.subheader("📧 Student Email Notifications Log")

if not email_notifications:
    st.info("No email notifications triggered yet.")
else:
    email_df = pd.DataFrame(email_notifications)[
        ["id", "recipient_name", "recipient_email", "event_type", "target_code", "subject", "delivery_status", "created_at"]
    ]
    st.dataframe(email_df, hide_index=True)

st.divider()
st.subheader("🧾 Audit Trail")

if not audit_logs:
    st.info("No audit log entries yet.")
else:
    audit_df = pd.DataFrame(audit_logs)[
        ["id", "actor", "action", "target_id", "details", "created_at"]
    ]
    st.dataframe(audit_df, hide_index=True)
    st.download_button(
        "Download audit trail (.csv)",
        data=audit_df.to_csv(index=False),
        file_name="audit_trail.csv",
        mime="text/csv",
        icon=":material/download:",
    )
