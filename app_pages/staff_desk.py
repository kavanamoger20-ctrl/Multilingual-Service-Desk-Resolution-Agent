"""Staff desk page: active queue for student escalations and bonafide requests."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import (
    clear_escalation_as_staff,
    get_staff_overview,
    resolve_escalation_as_staff,
    review_bonafide_as_staff,
)

api_key = st.session_state.get("api_key", "")

st.caption(
    "Active staff queue: answering or clearing a question removes it from this desk "
    "while keeping the complete record in History & Audit."
)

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
    st.error(
        f"**🚨 {len(urgent_esc)} Urgent / Sensitive Student Enquiry Pending!**\n\n"
        "Immediate staff review is required for sensitive/urgent student submissions below.",
        icon="🚨",
    )

c1, c2, c3 = st.columns(3)
c1.metric(
    "🚨 Pending questions",
    len(pending_esc),
    border=True,
    height="stretch",
)
c2.metric(
    "📜 Pending bonafide requests",
    len(pending_bon),
    border=True,
    height="stretch",
)
c3.metric(
    "💬 Total student queries logged",
    conv_count,
    border=True,
    height="stretch",
)

st.divider()
st.subheader("🚨 1. Pending Student Questions & Escalations")

if not pending_esc:
    st.info("✅ All caught up! No pending student questions on the Staff Desk. Answered and cleared items are saved in History & Audit.")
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
    st.dataframe(esc_df, hide_index=True)

    with st.container(border=True):
        st.markdown("**Answer or clear a pending question**")
        esc_options = {
            f"{e['ticket_code']} [{e['priority']}] — {e['student_name']} ({e['department']}) — {e['user_query'][:50]}": e
            for e in pending_esc
        }
        selected_esc_label = st.selectbox(
            "Select student question",
            list(esc_options.keys()),
            key="staff_esc_select",
        )
        staff_reply = st.text_input(
            "Staff answer / resolution note",
            placeholder="e.g., Directed student to Student Welfare Officer, Block A Room 105.",
            key="staff_esc_reply",
        )
        with st.container(horizontal=True):
            resolve_clicked = st.button(
                "Answer & Resolve",
                type="primary",
                icon=":material/check_circle:",
                key="resolve_esc_btn",
            )
            clear_clicked = st.button(
                "Clear Question",
                icon=":material/delete_sweep:",
                key="clear_esc_btn",
            )

        if resolve_clicked:
            if not staff_reply.strip():
                st.error("Please enter a staff answer before resolving.")
            else:
                chosen = esc_options[selected_esc_label]
                resolve_escalation_as_staff(
                    api_key=api_key,
                    ticket_code=chosen["ticket_code"],
                    staff_reply=staff_reply.strip(),
                    smtp_config=st.session_state.get("smtp_config"),
                )
                st.session_state["staff_flash"] = (
                    "success",
                    f"Answered {chosen['ticket_code']} for {chosen['student_name']} and triggered email notification to {chosen['student_email']}.",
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
st.subheader("📜 2. Pending Bonafide Certificate Queue")

if not pending_bon:
    st.info("✅ No pending bonafide requests right now.")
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
    st.dataframe(bon_df, hide_index=True)

    with st.container(border=True):
        st.markdown("**Review a pending bonafide request**")
        bon_options = {
            f"{b['request_code']} — {b['student_name']} ({b['department']}) — {b['purpose']}": b
            for b in pending_bon
        }
        selected_bon_label = st.selectbox(
            "Select bonafide request",
            list(bon_options.keys()),
            key="staff_bon_select",
        )
        remark = st.text_input(
            "Staff remark",
            value="Verified student enrollment in college records.",
            key="staff_bon_remark",
        )
        with st.container(horizontal=True):
            approve_clicked = st.button(
                "Approve request",
                type="primary",
                icon=":material/verified:",
                key="approve_bon_btn",
            )
            reject_clicked = st.button(
                "Reject request",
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
                smtp_config=st.session_state.get("smtp_config"),
            )
            st.session_state["staff_flash"] = (
                "success",
                f"Approved {chosen['request_code']} (Certificate: {cert_code}) and triggered email notification to {chosen['student_email']}.",
            )
            st.rerun()
        if reject_clicked:
            chosen = bon_options[selected_bon_label]
            review_bonafide_as_staff(
                api_key=api_key,
                request_code=chosen["request_code"],
                decision="Rejected",
                staff_remark=remark.strip() or "Rejected by staff",
                smtp_config=st.session_state.get("smtp_config"),
            )
            st.session_state["staff_flash"] = (
                "warning",
                f"Rejected {chosen['request_code']} and triggered email notification to {chosen['student_email']}.",
            )
            st.rerun()

if reviewed_bon:
    with st.expander(f"📁 Recently Reviewed Bonafide Requests ({len(reviewed_bon)})", expanded=False):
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
        st.dataframe(rev_df, hide_index=True)
