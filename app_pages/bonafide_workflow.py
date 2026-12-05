"""Bonafide certificate request workflow page (fully localized in EN / KN / Kanglish)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import (
    get_student_tickets_and_bonafides,
    mark_student_notifications_seen,
    submit_bonafide_request,
)
from i18n import LANG_CHOICES, get_app_language, t

api_key = st.session_state.get("api_key", "")
user = st.session_state.current_user
default_name = user["display_name"] if user else ""
default_email = user["email"] if user else ""
default_dept = user["department"] if user else "Computer Science"
dept_options = ["Computer Science", "Electronics", "Mechanical", "Civil", "Commerce"]
dept_index = dept_options.index(default_dept) if default_dept in dept_options else 0


def _sync_bon_lang(widget_key: str) -> None:
    chosen = st.session_state.get(widget_key, "English")
    st.session_state.preferred_language = chosen
    st.session_state["lang_selector"] = chosen
    st.session_state["chat_reply_lang"] = chosen
    st.session_state["bon_lang"] = chosen
    st.session_state["cert_download_lang"] = chosen
    st.session_state["student_report_lang"] = chosen


active_lang = get_app_language()
default_lang_idx = LANG_CHOICES.index(active_lang) if active_lang in LANG_CHOICES else 0

st.caption(t("bon_caption", active_lang))

col_form, col_info = st.columns([3, 2], vertical_alignment="top")

with col_form:
    language = st.radio(
        t("bon_cert_lang", active_lang),
        LANG_CHOICES,
        index=default_lang_idx,
        horizontal=True,
        key="bon_lang",
        on_change=_sync_bon_lang,
        args=("bon_lang",),
    )

    with st.form("bonafide_form", border=True, clear_on_submit=True):
        st.subheader(t("bon_form_title", active_lang))
        student_name = st.text_input(
            t("bon_name", active_lang),
            value=default_name,
            key="bon_name",
        )
        st.text_input(
            t("bon_email", active_lang),
            value=default_email,
            disabled=True,
            key="bon_email",
        )
        c1, c2 = st.columns(2)
        with c1:
            department = st.selectbox(
                t("bon_dept", active_lang),
                dept_options,
                index=dept_index,
                key="bon_dept",
            )
        with c2:
            semester = st.selectbox(
                t("bon_sem", active_lang),
                ["2nd Semester", "4th Semester", "6th Semester", "8th Semester"],
                key="bon_sem",
            )
        purpose = st.text_input(
            t("bon_purpose", active_lang),
            placeholder=t("bon_purpose_ph", active_lang),
            key="bon_purpose",
        )

        submitted = st.form_submit_button(
            t("bon_submit", active_lang),
            key="submit_bonafide_btn",
            type="primary",
            icon=":material/send:",
            width="stretch",
        )

    if submitted:
        if not student_name.strip() or not purpose.strip():
            st.error(t("bon_missing_err", active_lang), icon="⚠️")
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
                t("bon_submitted_ok", active_lang, lang=language, code=req_code),
                icon="📜",
            )

with col_info:
    with st.container(border=True):
        st.subheader(t("bon_how_title", active_lang))
        st.markdown(t("bon_how_steps", active_lang))

st.divider()
st.subheader(t("bon_my_reqs", active_lang))

requests_rows = get_student_tickets_and_bonafides(api_key)["bonafides"]
if any(r["status"] in ("Approved", "Rejected") for r in requests_rows):
    mark_student_notifications_seen(api_key)
if not requests_rows:
    st.info(t("bon_none", active_lang))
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
    st.dataframe(
        df,
        hide_index=True,
        column_config={
            "request_code": t("col_req_code", active_lang),
            "student_name": t("col_student_name", active_lang),
            "department": t("col_department", active_lang),
            "semester": t("col_semester", active_lang),
            "purpose": t("col_purpose", active_lang),
            "language": t("col_language", active_lang),
            "status": t("col_status", active_lang),
            "certificate_code": t("col_cert_code", active_lang),
            "staff_remark": t("col_remark", active_lang),
            "created_at": t("col_created_at", active_lang),
        },
    )

    approved = [r for r in requests_rows if r["status"] == "Approved"]
    if approved:
        st.subheader(t("bon_download_hdr", active_lang))
        options = {
            f"{r['request_code']} — {r['student_name']} [{r['language']}] ({r['certificate_code']})": r
            for r in approved
        }
        chosen_label = st.selectbox(
            t("bon_select_approved", active_lang),
            list(options.keys()),
            key="approved_cert_select",
        )
        chosen = options[chosen_label]
        cert_lang = st.radio(
            t("bon_format_lang", active_lang),
            LANG_CHOICES,
            index=LANG_CHOICES.index(active_lang) if active_lang in LANG_CHOICES else 0,
            horizontal=True,
            key="cert_download_lang",
            on_change=_sync_bon_lang,
            args=("cert_download_lang",),
        )

        if cert_lang == "Kannada":
            cert_text = (
                "========================================================\n"
                "             ಬೋನಾಫೈಡ್ ವಿದ್ಯಾರ್ಥಿ ಪ್ರಮಾಣಪತ್ರ             \n"
                "========================================================\n"
                f"ಪ್ರಮಾಣಪತ್ರ ಸಂಖ್ಯೆ : {chosen['certificate_code']}\n"
                f"ಅರ್ಜಿ ಸಂಖ್ಯೆ     : {chosen['request_code']}\n"
                f"ವಿತರಣಾ ದಿನಾಂಕ    : {chosen['reviewed_at']}\n\n"
                f"{chosen['student_name']} ({chosen['student_email']}) ಅವರು "
                f"{chosen['department']} ವಿಭಾಗದ {chosen['semester']} ವಿದ್ಯಾರ್ಥಿಯಾಗಿದ್ದಾರೆ "
                "ಎಂದು ದೃಢೀಕರಿಸಲಾಗಿದೆ.\n\n"
                f"ಉದ್ದೇಶ           : {chosen['purpose']}\n"
                f"ಸಿಬ್ಬಂದಿ ಟಿಪ್ಪಣಿ   : {chosen['staff_remark'] or 'ಪರಿಶೀಲಿಸಿ ಅನುಮೋದಿಸಲಾಗಿದೆ'}\n"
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
                t("bon_download_btn", active_lang, lang=cert_lang),
                data=cert_text,
                file_name=f"{chosen['certificate_code']}_{cert_lang.lower()}.txt",
                mime="text/plain",
                icon=":material/download:",
                type="primary",
            )
