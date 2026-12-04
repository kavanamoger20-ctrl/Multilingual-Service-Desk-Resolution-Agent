"""Bonafide certificate request workflow page (supports English, Kannada & Kanglish)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import (
    get_student_tickets_and_bonafides,
    mark_student_notifications_seen,
    submit_bonafide_request,
)

api_key = st.session_state.get("api_key", "")
user = st.session_state.current_user
default_name = user["display_name"] if user else ""
default_email = user["email"] if user else ""
default_dept = user["department"] if user else "Computer Science"
dept_options = ["Computer Science", "Electronics", "Mechanical", "Civil", "Commerce"]
dept_index = dept_options.index(default_dept) if default_dept in dept_options else 0

lang_choices = ["English", "Kannada", "Kanglish"]
preferred_lang = st.session_state.get("preferred_language", "English")
default_lang_idx = lang_choices.index(preferred_lang) if preferred_lang in lang_choices else 0

st.caption(
    "Submit a bonafide certificate request in your preferred certificate language "
    "(English, Kannada, or Kanglish). Staff receive your request immediately for approval."
)

col_form, col_info = st.columns([3, 2], vertical_alignment="top")

with col_form:
    with st.form("bonafide_form", border=True, clear_on_submit=True):
        st.subheader("📝 New Bonafide Request")
        student_name = st.text_input(
            "👤 Student Full Name",
            value=default_name,
            key="bon_name",
        )
        st.text_input(
            "📧 Student Email / Username",
            value=default_email,
            disabled=True,
            key="bon_email",
        )
        c1, c2 = st.columns(2)
        with c1:
            department = st.selectbox(
                "🏛️ Department",
                dept_options,
                index=dept_index,
                key="bon_dept",
            )
        with c2:
            semester = st.selectbox(
                "🎓 Semester",
                ["2nd Semester", "4th Semester", "6th Semester", "8th Semester"],
                key="bon_sem",
            )
        purpose = st.text_input(
            "📄 Purpose of Certificate",
            placeholder="e.g., Bank account opening / Scholarship / Bus pass",
            key="bon_purpose",
        )
        language = st.radio(
            "🌐 Preferred Certificate Language",
            lang_choices,
            index=default_lang_idx,
            horizontal=True,
            key="bon_lang",
        )

        submitted = st.form_submit_button(
            "Submit Bonafide Request",
            key="submit_bonafide_btn",
            type="primary",
            icon=":material/send:",
            width="stretch",
        )

    if submitted:
        if not student_name.strip() or not purpose.strip():
            st.error(
                "**Missing required fields**\n\n"
                "Please fill in your Student Name and Purpose.",
                icon="⚠️",
            )
        else:
            req_code = submit_bonafide_request(
                api_key=api_key,
                student_name=student_name.strip(),
                department=department,
                semester=semester,
                purpose=purpose.strip(),
                language=language,
            )
            st.success(
                f"**Bonafide request submitted ({language})**\n\n"
                f"Request **{req_code}** has been sent to the Staff Desk for review.",
                icon="📜",
            )

with col_info:
    with st.container(border=True):
        st.subheader("ℹ️ How This Workflow Works")
        st.markdown(
            "1. Choose your preferred certificate language (**English**, **Kannada**, or **Kanglish**).\n"
            "2. Submit your bonafide request using the form.\n"
            "3. College office staff review and **Approve** or **Reject** it on Staff Desk.\n"
            "4. Approved certificates become downloadable below in your selected language."
        )

st.divider()
st.subheader("📋 My Submitted Requests")

requests_rows = get_student_tickets_and_bonafides(api_key)["bonafides"]
if any(r["status"] in ("Approved", "Rejected") for r in requests_rows):
    mark_student_notifications_seen(api_key)
if not requests_rows:
    st.info("You have not submitted any bonafide requests yet.")
else:
    df = pd.DataFrame(requests_rows)[
        [
            "request_code",
            "student_name",
            "department",
            "semester",
            "purpose",
            "language",
            "status",
            "certificate_code",
            "staff_remark",
            "created_at",
        ]
    ]
    st.dataframe(df, hide_index=True)

    approved = [r for r in requests_rows if r["status"] == "Approved"]
    if approved:
        st.subheader("📥 Download Approved Certificate")
        options = {
            f"{r['request_code']} — {r['student_name']} [{r['language']}] ({r['certificate_code']})": r
            for r in approved
        }
        chosen_label = st.selectbox(
            "Select an approved request",
            list(options.keys()),
            key="approved_cert_select",
        )
        chosen = options[chosen_label]
        cert_lang = st.radio(
            "🌐 Format certificate in language",
            lang_choices,
            index=lang_choices.index(chosen["language"]) if chosen["language"] in lang_choices else 0,
            horizontal=True,
            key="cert_download_lang",
        )

        if cert_lang == "Kannada":
            cert_text = (
                "========================================================\n"
                "             ಬೋನಾಫೈಡ್ ವಿದ್ಯಾರ್ಥಿ ಪ್ರಮಾಣಪತ್ರ             \n"
                "         COLLEGE STUDENT BONAFIDE CERTIFICATE           \n"
                "========================================================\n"
                f"Certificate Code : {chosen['certificate_code']}\n"
                f"Request ID       : {chosen['request_code']}\n"
                f"Issued Date      : {chosen['reviewed_at']}\n\n"
                f"{chosen['student_name']} ({chosen['student_email']}) ಅವರು "
                f"{chosen['department']} ವಿಭಾಗದ {chosen['semester']} ವಿದ್ಯಾರ್ಥಿಯಾಗಿದ್ದಾರೆ "
                "ಎಂದು ದೃಢೀಕರಿಸಲಾಗಿದೆ.\n\n"
                f"Purpose / ಉದ್ದೇಶ : {chosen['purpose']}\n"
                f"Staff Remark     : {chosen['staff_remark'] or 'Verified and approved'}\n"
                "========================================================\n"
            )
        elif cert_lang == "Kanglish":
            cert_text = (
                "========================================================\n"
                "         COLLEGE STUDENT BONAFIDE CERTIFICATE           \n"
                "                   (KANGLISH EDITION)                   \n"
                "========================================================\n"
                f"Certificate Code : {chosen['certificate_code']}\n"
                f"Request ID       : {chosen['request_code']}\n"
                f"Issued Date      : {chosen['reviewed_at']}\n\n"
                f"{chosen['student_name']} ({chosen['student_email']}) avaru "
                f"{chosen['department']} department na {chosen['semester']} student aagiddare "
                "endu certify madalagide.\n\n"
                f"Purpose          : {chosen['purpose']}\n"
                f"Staff Remark     : {chosen['staff_remark'] or 'Verified and approved'}\n"
                "========================================================\n"
            )
        else:
            cert_text = (
                "========================================================\n"
                "         COLLEGE STUDENT BONAFIDE CERTIFICATE           \n"
                "========================================================\n"
                f"Certificate Code : {chosen['certificate_code']}\n"
                f"Request ID       : {chosen['request_code']}\n"
                f"Issued Date      : {chosen['reviewed_at']}\n\n"
                f"This is to certify that {chosen['student_name']} "
                f"({chosen['student_email']}) is a bonafide student of "
                f"{chosen['department']}, {chosen['semester']}.\n\n"
                f"Purpose          : {chosen['purpose']}\n"
                f"Staff Remark     : {chosen['staff_remark'] or 'Verified and approved'}\n"
                "========================================================\n"
            )
        with st.container(border=True):
            st.code(cert_text, language=None)
            st.download_button(
                f"Download certificate ({cert_lang}) (.txt)",
                data=cert_text,
                file_name=f"{chosen['certificate_code']}_{cert_lang.lower()}.txt",
                mime="text/plain",
                icon=":material/download:",
                type="primary",
            )
