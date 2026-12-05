"""Centralized UI localization strings for English, Kannada, and Kanglish."""

from __future__ import annotations

import streamlit as st

LANG_CHOICES = ["English", "Kannada", "Kanglish"]

TRANSLATIONS: dict[str, dict[str, str]] = {
    # Auth Portals (Login & Registration)
    "auth_login_sub": {
        "English": "Sign in to your {role} account",
        "Kannada": "ನಿಮ್ಮ {role} ಖಾತೆಗೆ ಸೈನ್ ಇನ್ ಮಾಡಿ",
        "Kanglish": "Nimma {role} account ge sign in madi",
    },
    "auth_reg_title": {
        "English": "{role} Registration",
        "Kannada": "{role} ನೋಂದಣಿ",
        "Kanglish": "{role} Registration",
    },
    "auth_reg_sub": {
        "English": "Create a new {role} account",
        "Kannada": "ಹೊಸ {role} ಖಾತೆಯನ್ನು ರಚಿಸಿ",
        "Kanglish": "Hosa {role} account create madi",
    },
    "auth_email": {
        "English": "📧 Email or Username",
        "Kannada": "📧 ಇಮೇಲ್ ಅಥವಾ ಬಳಕೆದಾರ ಹೆಸರು",
        "Kanglish": "📧 Email athava Username",
    },
    "auth_pw": {
        "English": "🔒 Password",
        "Kannada": "🔒 ಪಾಸ್‌ವರ್ಡ್",
        "Kanglish": "🔒 Password",
    },
    "auth_pw_ph": {
        "English": "Enter your password",
        "Kannada": "ನಿಮ್ಮ ಪಾಸ್‌ವರ್ಡ್ ನಮೂದಿಸಿ",
        "Kanglish": "Nimma password enter madi",
    },
    "auth_signin_btn": {
        "English": "Sign In as {role}",
        "Kannada": "{role} ಆಗಿ ಸೈನ್ ಇನ್ ಮಾಡಿ",
        "Kanglish": "{role} aagi Sign In madi",
    },
    "auth_go_reg": {
        "English": "New {role}? Register here",
        "Kannada": "ಹೊಸ {role}? ಇಲ್ಲಿ ನೋಂದಾಯಿಸಿ",
        "Kanglish": "Hosa {role}? Illi Register madi",
    },
    "auth_fullname": {
        "English": "👤 {role} Full Name",
        "Kannada": "👤 {role} ಪೂರ್ಣ ಹೆಸರು",
        "Kanglish": "👤 {role} Full Name",
    },
    "auth_dept": {
        "English": "🏛️ Department / Office",
        "Kannada": "🏛️ ವಿಭಾಗ / ಕಚೇರಿ",
        "Kanglish": "🏛️ Department / Office",
    },
    "auth_pw_min": {
        "English": "🔒 Password (min. 6 characters)",
        "Kannada": "🔒 ಪಾಸ್‌ವರ್ಡ್ (ಕನಿಷ್ಠ 6 ಅಕ್ಷರಗಳು)",
        "Kanglish": "🔒 Password (min. 6 characters)",
    },
    "auth_pw_confirm": {
        "English": "🔒 Confirm Password",
        "Kannada": "🔒 ಪಾಸ್‌ವರ್ಡ್ ದೃಢೀಕರಿಸಿ",
        "Kanglish": "🔒 Confirm Password",
    },
    "auth_reg_submit": {
        "English": "Register & Sign In",
        "Kannada": "ನೋಂದಾಯಿಸಿ ಮತ್ತು ಸೈನ್ ಇನ್ ಮಾಡಿ",
        "Kanglish": "Register & Sign In",
    },
    "auth_back_login": {
        "English": "🔐 Already registered? Back to Login",
        "Kannada": "🔐 ಈಗಾಗಲೇ ನೋಂದಾಯಿಸಿದ್ದೀರಾ? ಲಾಗಿನ್‌ಗೆ ಹಿಂತಿರುಗಿ",
        "Kanglish": "🔐 Already registered? Back to Login",
    },
    # Navigation & Sidebar
    "nav_student_login": {
        "English": "Student Login",
        "Kannada": "ವಿದ್ಯಾರ್ಥಿ ಲಾಗಿನ್",
        "Kanglish": "Student Login",
    },
    "nav_staff_login": {
        "English": "Staff Login",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಲಾಗಿನ್",
        "Kanglish": "Staff Login",
    },
    "nav_helpdesk_chat": {
        "English": "Helpdesk Chat",
        "Kannada": "ಸಹಾಯವಾಣಿ ಚಾಟ್",
        "Kanglish": "Helpdesk Chat",
    },
    "nav_bonafide": {
        "English": "Bonafide Request",
        "Kannada": "ಬೋನಾಫೈಡ್ ಅರ್ಜಿ",
        "Kanglish": "Bonafide Request",
    },
    "nav_my_tickets": {
        "English": "My Tickets & Replies",
        "Kannada": "ನನ್ನ ಟಿಕೆಟ್‌ಗಳು ಮತ್ತು ಉತ್ತರಗಳು",
        "Kanglish": "Nanna Tickets & Replies",
    },
    "nav_staff_desk": {
        "English": "Staff Desk",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಡೆಸ್ಕ್",
        "Kanglish": "Staff Desk",
    },
    "nav_history_audit": {
        "English": "History & Audit",
        "Kannada": "ಇತಿಹಾಸ ಮತ್ತು ಆಡಿಟ್",
        "Kanglish": "History & Audit",
    },
    "nav_approved_faqs": {
        "English": "Approved FAQs",
        "Kannada": "ಅನುಮೋದಿತ ಪ್ರಶ್ನೋತ್ತರಗಳು",
        "Kanglish": "Approved FAQs",
    },
    "sidebar_profile": {
        "English": "👤 Account Profile",
        "Kannada": "👤 ಖಾತೆ ವಿವರ",
        "Kanglish": "👤 Account Profile",
    },
    "sign_out": {
        "English": "Sign out",
        "Kannada": "ಸೈನ್ ಔಟ್",
        "Kanglish": "Sign out",
    },
    "sidebar_lang_header": {
        "English": "🌐 Language",
        "Kannada": "🌐 ಭಾಷೆ",
        "Kanglish": "🌐 Bhashe (Language)",
    },
    "sidebar_lang_label": {
        "English": "App, Certificates & Reports Language",
        "Kannada": "ಆ್ಯಪ್, ಪ್ರಮಾಣಪತ್ರ ಮತ್ತು ವರದಿ ಭಾಷೆ",
        "Kanglish": "App, Certificate & Report Language",
    },
    "optional_ai_key": {
        "English": "🔑 Optional AI Key",
        "Kannada": "🔑 ಐಚ್ಛಿಕ AI ಕೀ",
        "Kanglish": "🔑 Optional AI Key",
    },
    "gemini_key_label": {
        "English": "Gemini API key (optional)",
        "Kannada": "ಜೆಮಿನಿ API ಕೀ (ಐಚ್ಛಿಕ)",
        "Kanglish": "Gemini API key (optional)",
    },
    "gemini_key_ph": {
        "English": "Leave blank for built-in FAQ matcher",
        "Kannada": "ಅಂತರ್ನಿರ್ಮಿತ FAQ ವ್ಯವಸ್ಥೆಗಾಗಿ ಖಾಲಿ ಬಿಡಿ",
        "Kanglish": "Built-in FAQ matcher ge empty bidi",
    },
    "private_session": {
        "English": "🔒 Private API Session",
        "Kannada": "🔒 ಗೌಪ್ಯ API ಸೆಷನ್",
        "Kanglish": "🔒 Private API Session",
    },
    "role_student": {
        "English": "Student",
        "Kannada": "ವಿದ್ಯಾರ್ಥಿ",
        "Kanglish": "Student",
    },
    "role_staff": {
        "English": "Staff",
        "Kannada": "ಸಿಬ್ಬಂದಿ",
        "Kanglish": "Staff",
    },
    "welcome_registered": {
        "English": "Your private account has been created and connected with a unique encrypted session key.",
        "Kannada": "ನಿಮ್ಮ ಖಾಸಗಿ ಖಾತೆಯನ್ನು ರಚಿಸಲಾಗಿದೆ ಮತ್ತು ಸುರಕ್ಷಿತ ಸೆಷನ್ ಕೀಯೊಂದಿಗೆ ಸಂಪರ್ಕಿಸಲಾಗಿದೆ.",
        "Kanglish": "Nimma private account create aagide mattu unique encrypted session key jote connect aagide.",
    },
    # Helpdesk Chat
    "chat_lang_label": {
        "English": "🌐 Language (switches everything immediately)",
        "Kannada": "🌐 ಭಾಷೆ (ತಕ್ಷಣವೇ ಎಲ್ಲವೂ ಬದಲಾಗುತ್ತದೆ)",
        "Kanglish": "🌐 Language (taksanave ellavu change aagutte)",
    },
    "clear_btn": {
        "English": "🗑️ Clear",
        "Kannada": "🗑️ ಅಳಿಸಿ",
        "Kanglish": "🗑️ Clear",
    },
    "new_staff_update": {
        "English": "New Staff update",
        "Kannada": "ಸಿಬ್ಬಂದಿಯಿಂದ ಹೊಸ ಉತ್ತರ",
        "Kanglish": "Staff inda hosa update",
    },
    "mark_as_read": {
        "English": "✅ Mark as read",
        "Kannada": "✅ ಓದಿದ್ದೇನೆ",
        "Kanglish": "✅ Mark as read",
    },
    "question_prefix": {
        "English": "Question",
        "Kannada": "ಪ್ರಶ್ನೆ",
        "Kanglish": "Prashne",
    },
    "answer_prefix": {
        "English": "Answer",
        "Kannada": "ಉತ್ತರ",
        "Kanglish": "Uttara",
    },
    "conf_high": {
        "English": "Confidence: High",
        "Kannada": "ವಿಶ್ವಾಸಾರ್ಹತೆ: ಹೆಚ್ಚು",
        "Kanglish": "Confidence: High",
    },
    "conf_low": {
        "English": "Confidence: Low",
        "Kannada": "ವಿಶ್ವಾಸಾರ್ಹತೆ: ಕಡಿಮೆ",
        "Kanglish": "Confidence: Low",
    },
    "lang_badge": {
        "English": "Language",
        "Kannada": "ಭಾಷೆ",
        "Kanglish": "Bhashe",
    },
    "engine_badge": {
        "English": "Engine",
        "Kannada": "ಎಂಜಿನ್",
        "Kanglish": "Engine",
    },
    "approved_source": {
        "English": "Approved source",
        "Kannada": "ಅನುಮೋದಿತ ಮೂಲ",
        "Kanglish": "Approved source",
    },
    "no_source": {
        "English": "Approved source: None (no high-confidence FAQ match)",
        "Kannada": "ಅನುಮೋದಿತ ಮೂಲ: ಯಾವುದೂ ಇಲ್ಲ (ನಿಖರವಾದ FAQ ಸಿಗಲಿಲ್ಲ)",
        "Kanglish": "Approved source: Illa (high-confidence FAQ sigalilla)",
    },
    "forwarded_staff": {
        "English": "Forwarded to College Staff",
        "Kannada": "ಕಾಲೇಜು ಸಿಬ್ಬಂದಿಗೆ ಕಳುಹಿಸಲಾಗಿದೆ",
        "Kanglish": "College Staff ge forward madalagide",
    },
    "ticket_created_reason": {
        "English": "Ticket **{code}** created for Staff Desk review. Reason: {reason}",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲನೆಗಾಗಿ ಟಿಕೆಟ್ **{code}** ರಚಿಸಲಾಗಿದೆ. ಕಾರಣ: {reason}",
        "Kanglish": "Staff Desk review ge Ticket **{code}** create aagide. Reason: {reason}",
    },
    "send_to_staff_anyway": {
        "English": "📨 Send this question to Staff anyway",
        "Kannada": "📨 ಈ ಪ್ರಶ್ನೆಯನ್ನು ಸಿಬ್ಬಂದಿಗೆ ಕಳುಹಿಸಿ",
        "Kanglish": "📨 Ee prashneyanna Staff ge kalisi",
    },
    # Bonafide Workflow
    "bon_caption": {
        "English": "Submit a bonafide certificate request in your preferred language. Staff receive your request immediately for approval.",
        "Kannada": "ನಿಮ್ಮ ಆದ್ಯತೆಯ ಭಾಷೆಯಲ್ಲಿ ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರಕ್ಕಾಗಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ. ಅನುಮೋದನೆಗಾಗಿ ಸಿಬ್ಬಂದಿಗೆ ತಕ್ಷಣವೇ ತಲುಪುತ್ತದೆ.",
        "Kanglish": "Nimma preferred language nalli Bonafide certificate request submit madi. Approval ge Staff ge takshana sigutte.",
    },
    "bon_form_title": {
        "English": "📝 New Bonafide Request",
        "Kannada": "📝 ಹೊಸ ಬೋನಾಫೈಡ್ ಅರ್ಜಿ",
        "Kanglish": "📝 Hosa Bonafide Request",
    },
    "bon_name": {
        "English": "👤 Student Full Name",
        "Kannada": "👤 ವಿದ್ಯಾರ್ಥಿಯ ಪೂರ್ಣ ಹೆಸರು",
        "Kanglish": "👤 Student Full Name",
    },
    "bon_email": {
        "English": "📧 Student Email / Username",
        "Kannada": "📧 ವಿದ್ಯಾರ್ಥಿಯ ಇಮೇಲ್ / ಬಳಕೆದಾರ ಹೆಸರು",
        "Kanglish": "📧 Student Email / Username",
    },
    "bon_dept": {
        "English": "🏛️ Department",
        "Kannada": "🏛️ ವಿಭಾಗ",
        "Kanglish": "🏛️ Department",
    },
    "bon_sem": {
        "English": "🎓 Semester",
        "Kannada": "🎓 ಸೆಮಿಸ್ಟರ್",
        "Kanglish": "🎓 Semester",
    },
    "bon_purpose": {
        "English": "📄 Purpose of Certificate",
        "Kannada": "📄 ಪ್ರಮಾಣಪತ್ರದ ಉದ್ದೇಶ",
        "Kanglish": "📄 Certificate Purpose",
    },
    "bon_purpose_ph": {
        "English": "e.g., Bank account opening / Scholarship / Bus pass",
        "Kannada": "ಉದಾ: ಬ್ಯಾಂಕ್ ಖಾತೆ ತೆರೆಯಲು / ವಿದ್ಯಾರ್ಥಿವೇತನ / ಬಸ್ ಪಾಸ್",
        "Kanglish": "e.g., Bank account opening / Scholarship / Bus pass",
    },
    "bon_cert_lang": {
        "English": "🌐 Preferred Certificate Language",
        "Kannada": "🌐 ಪ್ರಮಾಣಪತ್ರದ ಆದ್ಯತೆಯ ಭಾಷೆ",
        "Kanglish": "🌐 Preferred Certificate Language",
    },
    "bon_submit": {
        "English": "Submit Bonafide Request",
        "Kannada": "ಬೋನಾಫೈಡ್ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ",
        "Kanglish": "Bonafide Request Submit Madi",
    },
    "bon_missing_err": {
        "English": "**Missing required fields**\n\nPlease fill in your Student Name and Purpose.",
        "Kannada": "**ಅಗತ್ಯವಿರುವ ಮಾಹಿತಿ ಖಾಲಿ ಇದೆ**\n\nದಯವಿಟ್ಟು ನಿಮ್ಮ ಹೆಸರು ಮತ್ತು ಉದ್ದೇಶವನ್ನು ನಮೂದಿಸಿ.",
        "Kanglish": "**Required fields missing**\n\nDayavittu Student Name mattu Purpose fill madi.",
    },
    "bon_submitted_ok": {
        "English": "**Bonafide request submitted ({lang})**\n\nRequest **{code}** has been sent to the Staff Desk for review.",
        "Kannada": "**ಬೋನಾಫೈಡ್ ಅರ್ಜಿ ಸಲ್ಲಿಸಲಾಗಿದೆ ({lang})**\n\nಅರ್ಜಿ **{code}** ಅನ್ನು ಪರಿಶೀಲನೆಗಾಗಿ ಸಿಬ್ಬಂದಿ ಡೆಸ್ಕ್‌ಗೆ ಕಳುಹಿಸಲಾಗಿದೆ.",
        "Kanglish": "**Bonafide request submit aagide ({lang})**\n\nRequest **{code}** review ge Staff Desk ge kalisalagide.",
    },
    "bon_how_title": {
        "English": "ℹ️ How This Workflow Works",
        "Kannada": "ℹ️ ಈ ಪ್ರಕ್ರಿಯೆ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ",
        "Kanglish": "ℹ️ Ee Workflow Hege Kelasa Madutte",
    },
    "bon_how_steps": {
        "English": (
            "1. Choose your preferred certificate language (**English**, **Kannada**, or **Kanglish**).\n"
            "2. Submit your bonafide request using the form.\n"
            "3. College office staff review and **Approve** or **Reject** it on Staff Desk.\n"
            "4. Approved certificates become downloadable below in your selected language."
        ),
        "Kannada": (
            "1. ನಿಮ್ಮ ಆದ್ಯತೆಯ ಪ್ರಮಾಣಪತ್ರದ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ (**English**, **Kannada**, ಅಥವಾ **Kanglish**).\n"
            "2. ಫಾರ್ಮ್ ಬಳಸಿ ನಿಮ್ಮ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಯನ್ನು ಸಲ್ಲಿಸಿ.\n"
            "3. ಕಾಲೇಜು ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲಿಸಿ **ಅನುಮೋದಿಸುತ್ತಾರೆ** ಅಥವಾ **ತಿರಸ್ಕರಿಸುತ್ತಾರೆ**.\n"
            "4. ಅನುಮೋದಿತ ಪ್ರಮಾಣಪತ್ರವನ್ನು ನಿಮ್ಮ ಆಯ್ಕೆಯ ಭಾಷೆಯಲ್ಲಿ ಕೆಳಗೆ ಡೌನ್‌ಲೋಡ್ ಮಾಡಬಹುದು."
        ),
        "Kanglish": (
            "1. Nimma preferred certificate language choose madi (**English**, **Kannada**, athava **Kanglish**).\n"
            "2. Form use madi bonafide request submit madi.\n"
            "3. College staff review madi Staff Desk nalli **Approve** athava **Reject** madtare.\n"
            "4. Approved certificates nimma selected language nalli kelage download madbohudu."
        ),
    },
    "bon_my_reqs": {
        "English": "📋 My Submitted Requests",
        "Kannada": "📋 ನನ್ನ ಸಲ್ಲಿಸಿದ ಅರ್ಜಿಗಳು",
        "Kanglish": "📋 Nanna Submitted Requests",
    },
    "bon_none": {
        "English": "You have not submitted any bonafide requests yet.",
        "Kannada": "ನೀವು ಇನ್ನೂ ಯಾವುದೇ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಯನ್ನು ಸಲ್ಲಿಸಿಲ್ಲ.",
        "Kanglish": "Neevu innu yavude bonafide request submit madilla.",
    },
    "bon_download_hdr": {
        "English": "📥 Download Approved Certificate",
        "Kannada": "📥 ಅನುಮೋದಿತ ಪ್ರಮಾಣಪತ್ರ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
        "Kanglish": "📥 Approved Certificate Download Madi",
    },
    "bon_select_approved": {
        "English": "Select an approved request",
        "Kannada": "ಅನುಮೋದಿತ ಅರ್ಜಿಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "Kanglish": "Approved request select madi",
    },
    "bon_format_lang": {
        "English": "🌐 Format certificate in language",
        "Kannada": "🌐 ಪ್ರಮಾಣಪತ್ರದ ಭಾಷೆಯನ್ನು ಆರಿಸಿ",
        "Kanglish": "🌐 Certificate language choose madi",
    },
    # My Tickets & Replies
    "tickets_caption": {
        "English": "🔒 Private view for **{email}** — only your own tickets and certificate requests are visible here.",
        "Kannada": "🔒 **{email}** ಗಾಗಿ ಗೌಪ್ಯ ವೀಕ್ಷಣೆ — ನಿಮ್ಮ ಸ್ವಂತ ಟಿಕೆಟ್‌ಗಳು ಮತ್ತು ಅರ್ಜಿಗಳು ಮಾತ್ರ ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತವೆ.",
        "Kanglish": "🔒 **{email}** ge private view — nimma svanta tickets mattu requests matra illi kanisutte.",
    },
    "tickets_filter": {
        "English": "🔍 Filter your tickets by code or keyword (optional)",
        "Kannada": "🔍 ಕೋಡ್ ಅಥವಾ ಪದದಿಂದ ನಿಮ್ಮ ಟಿಕೆಟ್‌ಗಳನ್ನು ಹುಡುಕಿ (ಐಚ್ಛಿಕ)",
        "Kanglish": "🔍 Ticket code athava keyword inda filter madi (optional)",
    },
    "tickets_report_lang": {
        "English": "🌐 Formal Report Language",
        "Kannada": "🌐 ಅಧಿಕೃತ ವರದಿ ಭಾಷೆ",
        "Kanglish": "🌐 Formal Report Language",
    },
    "tickets_download_report": {
        "English": "📥 Download Formal Report ({lang}) (.txt)",
        "Kannada": "📥 ಅಧಿಕೃತ ವರದಿ ಡೌನ್‌ಲೋಡ್ ({lang}) (.txt)",
        "Kanglish": "📥 Formal Report Download ({lang}) (.txt)",
    },
    "tickets_sec1": {
        "English": "🎫 1. My Escalated Questions & Staff Replies",
        "Kannada": "🎫 1. ನನ್ನ ಕಳುಹಿಸಿದ ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಸಿಬ್ಬಂದಿ ಉತ್ತರಗಳು",
        "Kanglish": "🎫 1. Nanna Escalated Questions & Staff Replies",
    },
    "tickets_none": {
        "English": "No escalated tickets under your account yet. Questions forwarded from Helpdesk Chat will appear here.",
        "Kannada": "ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ ಇನ್ನೂ ಯಾವುದೇ ಕಳುಹಿಸಿದ ಟಿಕೆಟ್‌ಗಳಿಲ್ಲ. ಸಹಾಯವಾಣಿ ಚಾಟ್‌ನಿಂದ ಕಳುಹಿಸಿದ ಪ್ರಶ್ನೆಗಳು ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತವೆ.",
        "Kanglish": "Nimma account nalli innu escalated tickets illa. Helpdesk Chat inda forward aada questions illi kanisutte.",
    },
    "tickets_your_q": {
        "English": "Your question",
        "Kannada": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ",
        "Kanglish": "Nimma prashne",
    },
    "tickets_waiting": {
        "English": "Waiting for staff review. Once a staff member replies, their answer will appear here.",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲನೆಗಾಗಿ ಕಾಯುತ್ತಿದೆ. ಸಿಬ್ಬಂದಿ ಉತ್ತರಿಸಿದ ತಕ್ಷಣ ಅವರ ಉತ್ತರ ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ.",
        "Kanglish": "Staff review ge wait madtide. Staff reply madidmele answer illi kanisutte.",
    },
    "tickets_cleared_info": {
        "English": "This ticket was reviewed and cleared by College Staff.",
        "Kannada": "ಈ ಟಿಕೆಟ್ ಅನ್ನು ಕಾಲೇಜು ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲಿಸಿ ಮುಕ್ತಾಯಗೊಳಿಸಿದ್ದಾರೆ.",
        "Kanglish": "Ee ticket na College Staff review madi clear madiddare.",
    },
    "tickets_sec2": {
        "English": "📜 2. My Bonafide Request Status",
        "Kannada": "📜 2. ನನ್ನ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಯ ಸ್ಥಿತಿ",
        "Kanglish": "📜 2. Nanna Bonafide Request Status",
    },
    "tickets_no_bon": {
        "English": "No bonafide certificate requests submitted under your account yet.",
        "Kannada": "ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ ಇನ್ನೂ ಯಾವುದೇ ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಅರ್ಜಿ ಸಲ್ಲಿಸಿಲ್ಲ.",
        "Kanglish": "Nimma account nalli innu yavude bonafide request submit madilla.",
    },
    # Staff Desk
    "staff_caption": {
        "English": "Active staff queue: answering or clearing a question removes it from this desk while keeping the complete record in History & Audit.",
        "Kannada": "ಸಕ್ರಿಯ ಸಿಬ್ಬಂದಿ ಪಟ್ಟಿ: ಪ್ರಶ್ನೆಗೆ ಉತ್ತರಿಸಿದಾಗ ಅಥವಾ ಅಳಿಸಿದಾಗ ಅದು ಇಲ್ಲಿಂದ ತೆಗೆದುಹಾಕಲ್ಪಡುತ್ತದೆ ಮತ್ತು ಇತಿಹಾಸ ಮತ್ತು ಆಡಿಟ್‌ನಲ್ಲಿ ಉಳಿಯುತ್ತದೆ.",
        "Kanglish": "Active staff queue: question answer athava clear madidre illinda hogutte mattu History & Audit nalli save aagirutte.",
    },
    "staff_urgent_alert": {
        "English": "**🚨 {n} Urgent / Sensitive Student Enquiry Pending!**\n\nImmediate staff review is required for sensitive/urgent student submissions below.",
        "Kannada": "**🚨 {n} ತುರ್ತು / ಸೂಕ್ಷ್ಮ ವಿದ್ಯಾರ್ಥಿ ದೂರು ಬಾಕಿ ಇದೆ!**\n\nಕೆಳಗಿನ ಸೂಕ್ಷ್ಮ/ತುರ್ತು ವಿದ್ಯಾರ್ಥಿ ಅರ್ಜಿಗಳಿಗೆ ತಕ್ಷಣದ ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿದೆ.",
        "Kanglish": "**🚨 {n} Urgent / Sensitive Student Enquiry Pending!**\n\nKelage iruva sensitive/urgent submissions ge takshana staff review beku.",
    },
    "staff_m1": {
        "English": "🚨 Pending questions",
        "Kannada": "🚨 ಬಾಕಿ ಇರುವ ಪ್ರಶ್ನೆಗಳು",
        "Kanglish": "🚨 Pending questions",
    },
    "staff_m2": {
        "English": "📜 Pending bonafide requests",
        "Kannada": "📜 ಬಾಕಿ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಗಳು",
        "Kanglish": "📜 Pending bonafide requests",
    },
    "staff_m3": {
        "English": "💬 Total student queries logged",
        "Kannada": "💬 ಒಟ್ಟು ವಿದ್ಯಾರ್ಥಿ ಪ್ರಶ್ನೆಗಳು",
        "Kanglish": "💬 Total student queries logged",
    },
    "staff_sec1": {
        "English": "🚨 1. Pending Student Questions & Escalations",
        "Kannada": "🚨 1. ಬಾಕಿ ಇರುವ ವಿದ್ಯಾರ್ಥಿ ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ದೂರುಗಳು",
        "Kanglish": "🚨 1. Pending Student Questions & Escalations",
    },
    "staff_all_caught_up": {
        "English": "✅ All caught up! No pending student questions on the Staff Desk. Answered and cleared items are saved in History & Audit.",
        "Kannada": "✅ ಎಲ್ಲವೂ ಪೂರ್ಣಗೊಂಡಿದೆ! ಸಿಬ್ಬಂದಿ ಡೆಸ್ಕ್‌ನಲ್ಲಿ ಬಾಕಿ ಪ್ರಶ್ನೆಗಳಿಲ್ಲ. ಉತ್ತರಿಸಿದ ಮತ್ತು ಅಳಿಸಿದ ದಾಖಲೆಗಳು ಇತಿಹಾಸ ಮತ್ತು ಆಡಿಟ್‌ನಲ್ಲಿವೆ.",
        "Kanglish": "✅ All caught up! Staff Desk nalli pending questions illa. Answered/cleared items History & Audit nalli save aagive.",
    },
    "staff_esc_box": {
        "English": "**Answer or clear a pending question**",
        "Kannada": "**ಬಾಕಿ ಇರುವ ಪ್ರಶ್ನೆಗೆ ಉತ್ತರಿಸಿ ಅಥವಾ ತೆಗೆದುಹಾಕಿ**",
        "Kanglish": "**Pending question ge answer athava clear madi**",
    },
    "staff_select_q": {
        "English": "Select student question",
        "Kannada": "ವಿದ್ಯಾರ್ಥಿ ಪ್ರಶ್ನೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "Kanglish": "Student question select madi",
    },
    "staff_reply_label": {
        "English": "Staff answer / resolution note",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಉತ್ತರ / ಪರಿಹಾರ ಟಿಪ್ಪಣಿ",
        "Kanglish": "Staff answer / resolution note",
    },
    "staff_reply_ph": {
        "English": "e.g., Directed student to Student Welfare Officer, Block A Room 105.",
        "Kannada": "ಉದಾ: ವಿದ್ಯಾರ್ಥಿ ಕಲ್ಯಾಣ ಅಧಿಕಾರಿ, ಬ್ಲಾಕ್ A ಕೊಠಡಿ 105 ಅನ್ನು ಸಂಪರ್ಕಿಸಲು ತಿಳಿಸಲಾಗಿದೆ.",
        "Kanglish": "e.g., Student Welfare Officer, Block A Room 105 ge bheti kodalu tilisalagide.",
    },
    "staff_resolve_btn": {
        "English": "Answer & Resolve",
        "Kannada": "ಉತ್ತರಿಸಿ ಮತ್ತು ಪರಿಹರಿಸಿ",
        "Kanglish": "Answer & Resolve",
    },
    "staff_clear_btn": {
        "English": "Clear Question",
        "Kannada": "ಪ್ರಶ್ನೆ ತೆಗೆದುಹಾಕಿ",
        "Kanglish": "Clear Question",
    },
    "staff_sec2": {
        "English": "📜 2. Pending Bonafide Certificate Queue",
        "Kannada": "📜 2. ಬಾಕಿ ಇರುವ ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಅರ್ಜಿಗಳು",
        "Kanglish": "📜 2. Pending Bonafide Certificate Queue",
    },
    "staff_no_bon": {
        "English": "✅ No pending bonafide requests right now.",
        "Kannada": "✅ ಸದ್ಯಕ್ಕೆ ಬಾಕಿ ಇರುವ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಗಳಿಲ್ಲ.",
        "Kanglish": "✅ Iga yavude pending bonafide requests illa.",
    },
    "staff_bon_box": {
        "English": "**Review a pending bonafide request**",
        "Kannada": "**ಬಾಕಿ ಇರುವ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಯನ್ನು ಪರಿಶೀಲಿಸಿ**",
        "Kanglish": "**Pending bonafide request review madi**",
    },
    "staff_select_bon": {
        "English": "Select bonafide request",
        "Kannada": "ಬೋನಾಫೈಡ್ ಅರ್ಜಿಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "Kanglish": "Bonafide request select madi",
    },
    "staff_remark_label": {
        "English": "Staff remark",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಟಿಪ್ಪಣಿ",
        "Kanglish": "Staff remark",
    },
    "staff_approve_btn": {
        "English": "Approve request",
        "Kannada": "ಅರ್ಜಿ ಅನುಮೋದಿಸಿ",
        "Kanglish": "Approve request",
    },
    "staff_reject_btn": {
        "English": "Reject request",
        "Kannada": "ಅರ್ಜಿ ತಿರಸ್ಕರಿಸಿ",
        "Kanglish": "Reject request",
    },
    "staff_reviewed_exp": {
        "English": "📁 Recently Reviewed Bonafide Requests ({n})",
        "Kannada": "📁 ಇತ್ತೀಚೆಗೆ ಪರಿಶೀಲಿಸಿದ ಬೋನಾಫೈಡ್ ಅರ್ಜಿಗಳು ({n})",
        "Kanglish": "📁 Recently Reviewed Bonafide Requests ({n})",
    },
    # History & Audit
    "hist_caption": {
        "English": "Database history (PII-masked): all student questions, answered/cleared escalations, and audit events remain stored here.",
        "Kannada": "ಡೇಟಾಬೇಸ್ ಇತಿಹಾಸ (ಗೌಪ್ಯ ಮಾಹಿತಿ ಮರೆಮಾಡಲಾಗಿದೆ): ಎಲ್ಲಾ ವಿದ್ಯಾರ್ಥಿ ಪ್ರಶ್ನೆಗಳು, ಉತ್ತರಿಸಿದ/ತೆಗೆದುಹಾಕಿದ ದೂರುಗಳು ಮತ್ತು ಆಡಿಟ್ ದಾಖಲೆಗಳು ಇಲ್ಲಿವೆ.",
        "Kanglish": "Database history (PII-masked): ella student questions, answered/cleared escalations mattu audit logs illi store aagirutte.",
    },
    "hist_conv": {
        "English": "💬 Student Conversation History (PII-Masked)",
        "Kannada": "💬 ವಿದ್ಯಾರ್ಥಿ ಸಂಭಾಷಣೆ ಇತಿಹಾಸ (ಗೌಪ್ಯತೆ ರಕ್ಷಿತ)",
        "Kanglish": "💬 Student Conversation History (PII-Masked)",
    },
    "hist_filter_lang": {
        "English": "🌐 Filter by language",
        "Kannada": "🌐 ಭಾಷೆಯ ಮೂಲಕ ಫಿಲ್ಟರ್ ಮಾಡಿ",
        "Kanglish": "🌐 Language filter",
    },
    "hist_esc": {
        "English": "📋 Escalation History (Pending, Resolved & Cleared)",
        "Kannada": "📋 ದೂರುಗಳ ಇತಿಹಾಸ (ಬಾಕಿ, ಪರಿಹರಿಸಿದ ಮತ್ತು ತೆಗೆದುಹಾಕಿದ)",
        "Kanglish": "📋 Escalation History (Pending, Resolved & Cleared)",
    },
    "hist_audit": {
        "English": "🧾 Audit Trail",
        "Kannada": "🧾 ಆಡಿಟ್ ದಾಖಲೆ",
        "Kanglish": "🧾 Audit Trail",
    },
    # Approved FAQs
    "faq_caption": {
        "English": "Single source of truth stored in SQLite (`approved_faqs`). The agent answers only from these approved entries.",
        "Kannada": "SQLite (`approved_faqs`) ನಲ್ಲಿ ಸಂಗ್ರಹಿಸಲಾದ ಅಧಿಕೃತ ಮಾಹಿತಿ. ಏಜೆಂಟ್ ಈ ಅನುಮೋದಿತ ಪ್ರಶ್ನೋತ್ತರಗಳಿಂದ ಮಾತ್ರ ಉತ್ತರಿಸುತ್ತದೆ.",
        "Kanglish": "SQLite (`approved_faqs`) nalli iruva official knowledge base. Agent ee approved entries inda matra answer madutte.",
    },
    "faq_search": {
        "English": "🔍 Search approved FAQs",
        "Kannada": "🔍 ಅನುಮೋದಿತ ಪ್ರಶ್ನೋತ್ತರಗಳನ್ನು ಹುಡುಕಿ",
        "Kanglish": "🔍 Approved FAQs search madi",
    },
    "faq_search_ph": {
        "English": "Search by keyword (e.g., library, bus, ಬೋನಾಫೈಡ್, timings)...",
        "Kannada": "ಕೀವರ್ಡ್ ಮೂಲಕ ಹುಡುಕಿ (ಉದಾ: ಗ್ರಂಥಾಲಯ, ಬಸ್, ಬೋನಾಫೈಡ್, ಸಮಯ)...",
        "Kanglish": "Keyword inda search madi (e.g., library, bus, ಬೋನಾಫೈಡ್, timings)...",
    },
    "faq_entries": {
        "English": "📖 Full Multilingual FAQ Entries",
        "Kannada": "📖 ಸಂಪೂರ್ಣ ಬಹುಭಾಷಾ FAQ ವಿವರಗಳು",
        "Kanglish": "📖 Full Multilingual FAQ Entries",
    },
    "bon_download_btn": {
        "English": "Download Certificate ({lang}) (.txt)",
        "Kannada": "ಪ್ರಮಾಣಪತ್ರ ಡೌನ್‌ಲೋಡ್ ({lang}) (.txt)",
        "Kanglish": "Certificate Download ({lang}) (.txt)",
    },
    "tickets_filter_ph": {
        "English": "e.g., ESC-2026-001 or BON-2026-001",
        "Kannada": "ಉದಾ: ESC-2026-001 ಅಥವಾ BON-2026-001",
        "Kanglish": "e.g., ESC-2026-001 or BON-2026-001",
    },
    "status_approved": {
        "English": "Approved",
        "Kannada": "ಅನುಮೋದಿತ",
        "Kanglish": "Approved",
    },
    "status_rejected": {
        "English": "Rejected",
        "Kannada": "ತಿರಸ್ಕರಿಸಲಾಗಿದೆ",
        "Kanglish": "Rejected",
    },
    "status_pending": {
        "English": "Pending",
        "Kannada": "ಬಾಕಿ ಇದೆ",
        "Kanglish": "Pending",
    },
    "status_resolved": {
        "English": "Resolved by Staff",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಪರಿಹರಿಸಿದ್ದಾರೆ",
        "Kanglish": "Resolved by Staff",
    },
    "status_cleared": {
        "English": "Cleared by Staff",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಮುಕ್ತಾಯಗೊಳಿಸಿದ್ದಾರೆ",
        "Kanglish": "Cleared by Staff",
    },
    "status_pending_review": {
        "English": "Pending Staff Review",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲನೆ ಬಾಕಿ",
        "Kanglish": "Pending Staff Review",
    },
    "staff_reply_hdr": {
        "English": "Staff reply",
        "Kannada": "ಸಿಬ್ಬಂದಿ ಉತ್ತರ",
        "Kanglish": "Staff reply",
    },
    "staff_err_empty": {
        "English": "Please enter a staff answer before resolving.",
        "Kannada": "ಪರಿಹರಿಸುವ ಮೊದಲು ದಯವಿಟ್ಟು ಸಿಬ್ಬಂದಿ ಉತ್ತರವನ್ನು ನಮೂದಿಸಿ.",
        "Kanglish": "Resolve maduva munche Staff answer enter madi.",
    },
    "hist_no_conv": {
        "English": "No conversations recorded yet.",
        "Kannada": "ಇನ್ನೂ ಯಾವುದೇ ಸಂಭಾಷಣೆ ದಾಖಲಾಗಿಲ್ಲ.",
        "Kanglish": "Innu yavude conversations record aagilla.",
    },
    "hist_no_esc": {
        "English": "No escalation records yet.",
        "Kannada": "ಇನ್ನೂ ಯಾವುದೇ ದೂರು ದಾಖಲಾಗಿಲ್ಲ.",
        "Kanglish": "Innu yavude escalation records illa.",
    },
    "hist_no_audit": {
        "English": "No audit log entries yet.",
        "Kannada": "ಇನ್ನೂ ಯಾವುದೇ ಆಡಿಟ್ ದಾಖಲೆಗಳಿಲ್ಲ.",
        "Kanglish": "Innu yavude audit logs illa.",
    },
    # Table column headers
    "col_req_code": {"English": "Request Code", "Kannada": "ಅರ್ಜಿ ಸಂಖ್ಯೆ", "Kanglish": "Request Code"},
    "col_ticket_code": {"English": "Ticket Code", "Kannada": "ಟಿಕೆಟ್ ಸಂಖ್ಯೆ", "Kanglish": "Ticket Code"},
    "col_student_name": {"English": "Student Name", "Kannada": "ವಿದ್ಯಾರ್ಥಿ ಹೆಸರು", "Kanglish": "Student Name"},
    "col_student_email": {"English": "Student Email", "Kannada": "ವಿದ್ಯಾರ್ಥಿ ಇಮೇಲ್", "Kanglish": "Student Email"},
    "col_department": {"English": "Department", "Kannada": "ವಿಭಾಗ", "Kanglish": "Department"},
    "col_semester": {"English": "Semester", "Kannada": "ಸೆಮಿಸ್ಟರ್", "Kanglish": "Semester"},
    "col_purpose": {"English": "Purpose", "Kannada": "ಉದ್ದೇಶ", "Kanglish": "Purpose"},
    "col_language": {"English": "Language", "Kannada": "ಭಾಷೆ", "Kanglish": "Language"},
    "col_status": {"English": "Status", "Kannada": "ಸ್ಥಿತಿ", "Kanglish": "Status"},
    "col_cert_code": {"English": "Certificate Code", "Kannada": "ಪ್ರಮಾಣಪತ್ರ ಸಂಖ್ಯೆ", "Kanglish": "Certificate Code"},
    "col_remark": {"English": "Staff Remark", "Kannada": "ಸಿಬ್ಬಂದಿ ಟಿಪ್ಪಣಿ", "Kanglish": "Staff Remark"},
    "col_priority": {"English": "Priority", "Kannada": "ಆದ್ಯತೆ", "Kanglish": "Priority"},
    "col_query": {"English": "Question", "Kannada": "ಪ್ರಶ್ನೆ", "Kanglish": "Prashne"},
    "col_answer": {"English": "Answer", "Kannada": "ಉತ್ತರ", "Kanglish": "Uttara"},
    "col_reason": {"English": "Reason", "Kannada": "ಕಾರಣ", "Kanglish": "Reason"},
    "col_reply": {"English": "Staff Reply", "Kannada": "ಸಿಬ್ಬಂದಿ ಉತ್ತರ", "Kanglish": "Staff Reply"},
    "col_reviewed_by": {"English": "Reviewed By", "Kannada": "ಪರಿಶೀಲಿಸಿದವರು", "Kanglish": "Reviewed By"},
    "col_created_at": {"English": "Created At", "Kannada": "ರಚಿಸಿದ ಸಮಯ", "Kanglish": "Created At"},
    "col_updated_at": {"English": "Updated At", "Kannada": "ನವೀಕರಿಸಿದ ಸಮಯ", "Kanglish": "Updated At"},
    "col_actor": {"English": "Actor", "Kannada": "ಬಳಕೆದಾರ", "Kanglish": "Actor"},
    "col_action": {"English": "Action", "Kannada": "ಕ್ರಿಯೆ", "Kanglish": "Action"},
    "col_target": {"English": "Target ID", "Kannada": "ಗುರಿ ಸಂಖ್ಯೆ", "Kanglish": "Target ID"},
    "col_details": {"English": "Details", "Kannada": "ವಿವರಗಳು", "Kanglish": "Details"},
    "col_source": {"English": "Source ID", "Kannada": "ಮೂಲ ID", "Kanglish": "Source ID"},
    "col_conf": {"English": "Confidence", "Kannada": "ವಿಶ್ವಾಸಾರ್ಹತೆ", "Kanglish": "Confidence"},
}


def get_app_language() -> str:
    lang = st.session_state.get("preferred_language", "English")
    return lang if lang in LANG_CHOICES else "English"


def t(key: str, ui_lang: str | None = None, **kwargs: object) -> str:
    """Return localized string for key in the active (or specified) language."""
    active = ui_lang or get_app_language()
    if active not in LANG_CHOICES:
        active = "English"
    entry = TRANSLATIONS.get(key)
    if not entry:
        return key
    text = entry.get(active) or entry.get("English", key)
    return text.format(**kwargs) if kwargs else text
