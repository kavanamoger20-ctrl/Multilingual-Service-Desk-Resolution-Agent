"""Staff-only conversation history, escalation archive, and immutable audit trail."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import get_staff_history_and_audit
from i18n import get_app_language, t

api_key = st.session_state.get("api_key", "")
active_lang = get_app_language()

st.caption(t("hist_caption", active_lang))

data = get_staff_history_and_audit(api_key)
conversations = data["conversations"]
escalations = data["escalations"]
audit_logs = data["audit_logs"]

st.subheader(t("hist_conv", active_lang))

if not conversations:
    st.info(t("hist_no_conv", active_lang))
else:
    conv_df = pd.DataFrame(conversations)
    lang_filter = st.radio(
        t("hist_filter_lang", active_lang),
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
    st.dataframe(
        filtered[display_cols],
        hide_index=True,
        column_config={
            "student_name": t("col_student_name", active_lang),
            "student_email": t("col_student_email", active_lang),
            "department": t("col_department", active_lang),
            "language": t("col_language", active_lang),
            "user_query": t("col_query", active_lang),
            "bot_answer": t("col_answer", active_lang),
            "source_id": t("col_source", active_lang),
            "confidence_label": t("col_conf", active_lang),
            "created_at": t("col_created_at", active_lang),
        },
    )
    st.download_button(
        "CSV",
        data=filtered[display_cols].to_csv(index=False),
        file_name="conversation_history.csv",
        mime="text/csv",
        icon=":material/download:",
    )

st.divider()
st.subheader(t("hist_esc", active_lang))

if not escalations:
    st.info(t("hist_no_esc", active_lang))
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
    st.dataframe(
        esc_hist_df,
        hide_index=True,
        column_config={
            "ticket_code": t("col_ticket_code", active_lang),
            "student_name": t("col_student_name", active_lang),
            "student_email": t("col_student_email", active_lang),
            "department": t("col_department", active_lang),
            "priority": t("col_priority", active_lang),
            "language": t("col_language", active_lang),
            "user_query": t("col_query", active_lang),
            "status": t("col_status", active_lang),
            "staff_reply": t("col_reply", active_lang),
            "reviewed_by": t("col_reviewed_by", active_lang),
            "created_at": t("col_created_at", active_lang),
            "updated_at": t("col_updated_at", active_lang),
        },
    )

st.divider()
st.subheader(t("hist_audit", active_lang))

if not audit_logs:
    st.info(t("hist_no_audit", active_lang))
else:
    audit_df = pd.DataFrame(audit_logs)[
        ["id", "actor", "action", "target_id", "details", "created_at"]
    ]
    st.dataframe(
        audit_df,
        hide_index=True,
        column_config={
            "actor": t("col_actor", active_lang),
            "action": t("col_action", active_lang),
            "target_id": t("col_target", active_lang),
            "details": t("col_details", active_lang),
            "created_at": t("col_created_at", active_lang),
        },
    )
    st.download_button(
        "CSV",
        data=audit_df.to_csv(index=False),
        file_name="audit_trail.csv",
        mime="text/csv",
        icon=":material/download:",
    )
