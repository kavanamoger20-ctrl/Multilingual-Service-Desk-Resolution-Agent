"""Staff desk page: active localized queue for student escalations and bonafide requests."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import (
    clear_escalation_as_staff,
    get_staff_overview,
    resolve_escalation_as_staff,
    review_bonafide_as_staff,
)
from i18n import get_app_language, t

api_key = st.session_state.get("api_key", "")
active_lang = get_app_language()

st.caption(t("staff_caption", active_lang))

if flash := st.session_state.pop("staff_flash", None):
    kind, msg = flash
    if kind == "success":
        st.success(msg)
    else:
        st.warning(msg)

overview = get_staff_overview(api_key)
escalations = overview["escalations"]
bonafides = overview["bonafides"]
conv_count = overview["conversation_count"]

pending_esc = [e for e in escalations if e["status"] == "Pending Staff Review"]
urgent_esc = [e for e in pending_esc if e["priority"] == "Urgent - Sensitive"]
pending_bon = [b for b in bonafides if b["status"] == "Pending"]
reviewed_bon = [b for b in bonafides if b["status"] != "Pending"]

if urgent_esc:
    st.error(t("staff_urgent_alert", active_lang, n=len(urgent_esc)), icon="🚨")

c1, c2, c3 = st.columns(3)
c1.metric(t("staff_m1", active_lang), len(pending_esc), border=True, height="stretch")
c2.metric(t("staff_m2", active_lang), len(pending_bon), border=True, height="stretch")
c3.metric(t("staff_m3", active_lang), conv_count, border=True, height="stretch")

st.divider()
st.subheader(t("staff_sec1", active_lang))

if not pending_esc:
    st.info(t("staff_all_caught_up", active_lang))
else:
    esc_df = pd.DataFrame(pending_esc)[
        [
            "ticket_code",
            "student_name",
            "student_email",
            "department",
            "priority",
            "language",
            "user_query",
            "reason",
            "created_at",
        ]
    ]
    st.dataframe(
        esc_df,
        hide_index=True,
        column_config={
            "ticket_code": t("col_ticket_code", active_lang),
            "student_name": t("col_student_name", active_lang),
            "student_email": t("col_student_email", active_lang),
            "department": t("col_department", active_lang),
            "priority": t("col_priority", active_lang),
            "language": t("col_language", active_lang),
            "user_query": t("col_query", active_lang),
            "reason": t("col_reason", active_lang),
            "created_at": t("col_created_at", active_lang),
        },
    )

    with st.container(border=True):
        st.markdown(t("staff_esc_box", active_lang))
        esc_options = {
            f"{e['ticket_code']} [{e['priority']}] — {e['student_name']} ({e['department']}) — {e['user_query'][:50]}": e
            for e in pending_esc
        }
        selected_esc_label = st.selectbox(
            t("staff_select_q", active_lang),
            list(esc_options.keys()),
            key="staff_esc_select",
        )
        staff_reply = st.text_input(
            t("staff_reply_label", active_lang),
            placeholder=t("staff_reply_ph", active_lang),
            key="staff_esc_reply",
        )
        with st.container(horizontal=True):
            resolve_clicked = st.button(
                t("staff_resolve_btn", active_lang),
                type="primary",
                icon=":material/check_circle:",
                key="resolve_esc_btn",
            )
            clear_clicked = st.button(
                t("staff_clear_btn", active_lang),
                icon=":material/delete_sweep:",
                key="clear_esc_btn",
            )

        if resolve_clicked:
            if not staff_reply.strip():
                st.error(t("staff_err_empty", active_lang))
            else:
                chosen = esc_options[selected_esc_label]
                resolve_escalation_as_staff(
                    api_key=api_key,
                    ticket_code=chosen["ticket_code"],
                    staff_reply=staff_reply.strip(),
                )
                st.session_state["staff_flash"] = (
                    "success",
                    f"Answered {chosen['ticket_code']} for {chosen['student_name']}. Removed from active desk and saved to History & Audit.",
                )
                st.rerun()

        if clear_clicked:
            chosen = esc_options[selected_esc_label]
            clear_escalation_as_staff(
                api_key=api_key,
                ticket_code=chosen["ticket_code"],
            )
            st.session_state["staff_flash"] = (
                "warning",
                f"Cleared {chosen['ticket_code']} from Staff Desk. Full record remains saved in History & Audit.",
            )
            st.rerun()

st.divider()
st.subheader(t("staff_sec2", active_lang))

if not pending_bon:
    st.info(t("staff_no_bon", active_lang))
else:
    bon_df = pd.DataFrame(pending_bon)[
        [
            "request_code",
            "student_name",
            "student_email",
            "department",
            "semester",
            "purpose",
            "status",
            "created_at",
        ]
    ]
    st.dataframe(
        bon_df,
        hide_index=True,
        column_config={
            "request_code": t("col_req_code", active_lang),
            "student_name": t("col_student_name", active_lang),
            "student_email": t("col_student_email", active_lang),
            "department": t("col_department", active_lang),
            "semester": t("col_semester", active_lang),
            "purpose": t("col_purpose", active_lang),
            "status": t("col_status", active_lang),
            "created_at": t("col_created_at", active_lang),
        },
    )

    with st.container(border=True):
        st.markdown(t("staff_bon_box", active_lang))
        bon_options = {
            f"{b['request_code']} — {b['student_name']} ({b['department']}) — {b['purpose']}": b
            for b in pending_bon
        }
        selected_bon_label = st.selectbox(
            t("staff_select_bon", active_lang),
            list(bon_options.keys()),
            key="staff_bon_select",
        )
        remark = st.text_input(
            t("staff_remark_label", active_lang),
            value="Verified student enrollment in college records.",
            key="staff_bon_remark",
        )
        with st.container(horizontal=True):
            approve_clicked = st.button(
                t("staff_approve_btn", active_lang),
                type="primary",
                icon=":material/verified:",
                key="approve_bon_btn",
            )
            reject_clicked = st.button(
                t("staff_reject_btn", active_lang),
                icon=":material/cancel:",
                key="reject_bon_btn",
            )

        if approve_clicked:
            chosen = bon_options[selected_bon_label]
            cert_code = review_bonafide_as_staff(
                api_key=api_key,
                request_code=chosen["request_code"],
                decision="Approved",
                staff_remark=remark.strip(),
            )
            st.session_state["staff_flash"] = (
                "success",
                f"Approved {chosen['request_code']} (Certificate: {cert_code}).",
            )
            st.rerun()
        if reject_clicked:
            chosen = bon_options[selected_bon_label]
            review_bonafide_as_staff(
                api_key=api_key,
                request_code=chosen["request_code"],
                decision="Rejected",
                staff_remark=remark.strip() or "Rejected by staff",
            )
            st.session_state["staff_flash"] = (
                "warning",
                f"Rejected {chosen['request_code']}.",
            )
            st.rerun()

if reviewed_bon:
    with st.expander(t("staff_reviewed_exp", active_lang, n=len(reviewed_bon)), expanded=False):
        rev_df = pd.DataFrame(reviewed_bon)[
            [
                "request_code",
                "student_name",
                "department",
                "purpose",
                "status",
                "certificate_code",
                "reviewed_by",
                "reviewed_at",
            ]
        ]
        st.dataframe(
            rev_df,
            hide_index=True,
            column_config={
                "request_code": t("col_req_code", active_lang),
                "student_name": t("col_student_name", active_lang),
                "department": t("col_department", active_lang),
                "purpose": t("col_purpose", active_lang),
                "status": t("col_status", active_lang),
                "certificate_code": t("col_cert_code", active_lang),
                "reviewed_by": t("col_reviewed_by", active_lang),
                "reviewed_at": t("col_updated_at", active_lang),
            },
        )
