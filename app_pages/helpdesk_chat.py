"""Helpdesk chat page: multilingual query interface with full UI localization."""

from __future__ import annotations

import uuid

import streamlit as st

from backend import (
    escalate_question_to_staff,
    get_approved_faqs,
    get_student_unread_notifications,
    mark_student_notifications_seen,
    process_student_question,
)
from i18n import LANG_CHOICES, get_app_language, t

api_key = st.session_state.get("api_key", "")


def _sync_chat_lang() -> None:
    chosen = st.session_state.get("chat_reply_lang", "English")
    st.session_state.preferred_language = chosen
    st.session_state["lang_selector"] = chosen
    st.session_state["bon_lang"] = chosen
    st.session_state["cert_download_lang"] = chosen
    st.session_state["student_report_lang"] = chosen


active_lang = get_app_language()

# Show ONLY unread staff replies/approvals; disappears once marked read or viewed in My Tickets
unread = get_student_unread_notifications(api_key)
unread_tickets = unread["tickets"]
unread_bonafides = unread["bonafides"]
if unread_tickets or unread_bonafides:
    lines: list[str] = []
    if unread_tickets:
        latest_t = unread_tickets[0]
        lines.append(
            f"📩 **{latest_t['ticket_code']}** ({latest_t['user_query']}): {latest_t['staff_reply']}"
        )
    if unread_bonafides:
        latest_b = unread_bonafides[0]
        lines.append(
            f"📜 **{latest_b['request_code']}** — **{latest_b['status']}** ({latest_b['purpose']})"
        )
    total_unread = len(unread_tickets) + len(unread_bonafides)
    col_alert, col_dismiss = st.columns([5, 1], vertical_alignment="center")
    with col_alert:
        st.success(
            f"**{t('new_staff_update', active_lang)} ({total_unread})**\n\n" + "\n\n".join(lines),
            icon="🔔",
        )
    with col_dismiss:
        st.button(
            t("mark_as_read", active_lang),
            key="dismiss_unread_alerts_btn",
            width="stretch",
            on_click=mark_student_notifications_seen,
            args=(api_key,),
        )

default_idx = LANG_CHOICES.index(active_lang) if active_lang in LANG_CHOICES else 0

col_lang, col_clear = st.columns([5, 1], vertical_alignment="bottom")
with col_lang:
    selected_lang_label = st.radio(
        t("chat_lang_label", active_lang),
        LANG_CHOICES,
        index=default_idx,
        horizontal=True,
        key="chat_reply_lang",
        on_change=_sync_chat_lang,
    )
with col_clear:
    if st.session_state.chat_messages:
        if st.button(t("clear_btn", active_lang), key="clear_chat_btn", width="stretch"):
            st.session_state.chat_messages = []
            st.rerun()

resolved_lang_pref = selected_lang_label

SUGGESTIONS_BY_LANG = {
    "English": {
        "📚 Library timings": "What are the library timings and how many books can I borrow?",
        "📜 Bonafide process": "How do I apply for a Bonafide Certificate?",
        "🎓 Hall ticket": "When are hall tickets issued for semester exams?",
        "🚌 Bus pass": "How do I apply for a college bus pass?",
    },
    "Kannada": {
        "📚 ಗ್ರಂಥಾಲಯ ಸಮಯ": "ಗ್ರಂಥಾಲಯದ ಸಮಯ ಮತ್ತು ಎಷ್ಟು ಪುಸ್ತಕಗಳನ್ನು ಪಡೆಯಬಹುದು?",
        "📜 ಬೋನಾಫೈಡ್ ಪ್ರಕ್ರಿಯೆ": "ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಹೇಗೆ ಪಡೆಯುವುದು?",
        "🎓 ಹಾಲ್ ಟಿಕೆಟ್": "ಪರೀಕ್ಷೆಯ ಹಾಲ್ ಟಿಕೆಟ್ ಯಾವಾಗ ಸಿಗುತ್ತದೆ?",
        "🚌 ಬಸ್ ಪಾಸ್": "ಕಾಲೇಜು ಬಸ್ ಪಾಸ್ ಹೇಗೆ ಪಡೆಯುವುದು?",
    },
    "Kanglish": {
        "📚 Library timings": "Library timings yavaga mattu eshtu books borrow madbohudu?",
        "📜 Bonafide process": "Bonafide certificate hege apply madodu?",
        "🎓 Hall ticket": "Hall ticket yavaga sigutte?",
        "🚌 Bus pass": "Bus pass hege apply madodu?",
    },
}
SUGGESTIONS = SUGGESTIONS_BY_LANG.get(resolved_lang_pref, SUGGESTIONS_BY_LANG["English"])

PLACEHOLDERS_BY_LANG = {
    "English": "Ask your college question in English, Kannada, or Kanglish (e.g., What are the library timings?)...",
    "Kannada": "ನಿಮ್ಮ ಕಾಲೇಜು ಪ್ರಶ್ನೆಯನ್ನು ಕನ್ನಡದಲ್ಲಿ ಕೇಳಿ (ಉದಾ: ಗ್ರಂಥಾಲಯದ ಸಮಯ ಏನು?)...",
    "Kanglish": "Nimma college prashneyanna Kanglish nalli keli (e.g., Library timings yavaga?)...",
}

_PRESET_FAQ_QUESTIONS: dict[str, dict[str, str]] = {
    "FAQ-04": {
        "English": SUGGESTIONS_BY_LANG["English"]["📚 Library timings"],
        "Kannada": SUGGESTIONS_BY_LANG["Kannada"]["📚 ಗ್ರಂಥಾಲಯ ಸಮಯ"],
        "Kanglish": SUGGESTIONS_BY_LANG["Kanglish"]["📚 Library timings"],
    },
    "FAQ-01": {
        "English": SUGGESTIONS_BY_LANG["English"]["📜 Bonafide process"],
        "Kannada": SUGGESTIONS_BY_LANG["Kannada"]["📜 ಬೋನಾಫೈಡ್ ಪ್ರಕ್ರಿಯೆ"],
        "Kanglish": SUGGESTIONS_BY_LANG["Kanglish"]["📜 Bonafide process"],
    },
    "FAQ-02": {
        "English": SUGGESTIONS_BY_LANG["English"]["🎓 Hall ticket"],
        "Kannada": SUGGESTIONS_BY_LANG["Kannada"]["🎓 ಹಾಲ್ ಟಿಕೆಟ್"],
        "Kanglish": SUGGESTIONS_BY_LANG["Kanglish"]["🎓 Hall ticket"],
    },
    "FAQ-05": {
        "English": SUGGESTIONS_BY_LANG["English"]["🚌 Bus pass"],
        "Kannada": SUGGESTIONS_BY_LANG["Kannada"]["🚌 ಬಸ್ ಪಾಸ್"],
        "Kanglish": SUGGESTIONS_BY_LANG["Kanglish"]["🚌 Bus pass"],
    },
}
_ALL_PRESET_TEXTS = {
    q for lang_map in _PRESET_FAQ_QUESTIONS.values() for q in lang_map.values()
}

quick_prompt = None
with st.container(horizontal=True, vertical_alignment="center"):
    for idx, (label, q_text) in enumerate(SUGGESTIONS.items()):
        if st.button(label, key=f"quick_topic_{idx}"):
            quick_prompt = q_text

prompt = st.chat_input(
    placeholder=PLACEHOLDERS_BY_LANG.get(resolved_lang_pref, PLACEHOLDERS_BY_LANG["English"])
)
if quick_prompt and not prompt:
    prompt = quick_prompt

if prompt:
    result = process_student_question(
        api_key=api_key,
        session_id=st.session_state.session_id,
        query_text=prompt,
        preferred_language=resolved_lang_pref,
        gemini_api_key=st.session_state.gemini_api_key,
    )
    user_msg = {"id": uuid.uuid4().hex, "role": "user", "content": prompt}
    assistant_msg = {
        "id": uuid.uuid4().hex,
        "role": "assistant",
        "user_query": prompt,
        "content": result["answer"],
        "language": result["language"],
        "source_id": result["source_id"],
        "source_title": result["source_title"],
        "source_ref": result["source_ref"],
        "confidence_label": result["confidence_label"],
        "confidence_score": result["confidence_score"],
        "escalated": result["escalated"],
        "escalation_reason": result["escalation_reason"],
        "ticket_code": result["ticket_code"],
        "engine_used": result["engine_used"],
    }
    st.session_state.chat_messages.append(user_msg)
    st.session_state.chat_messages.append(assistant_msg)


def _send_manual_escalation(msg_idx: int) -> None:
    target = st.session_state.chat_messages[msg_idx]
    ticket_code = escalate_question_to_staff(
        api_key=api_key,
        session_id=st.session_state.session_id,
        language=target["language"],
        query_text=target["user_query"],
    )
    target["escalated"] = True
    target["ticket_code"] = ticket_code
    target["escalation_reason"] = "Student requested direct staff follow-up"


faq_by_id = {f["id"]: f for f in get_approved_faqs()}


def _display_answer_for_lang(msg: dict) -> tuple[str, str, str]:
    """Return (answer_text, title_text, display_lang) honoring live language switching."""
    src_id = msg.get("source_id")
    if src_id and src_id in faq_by_id and resolved_lang_pref in LANG_CHOICES:
        faq = faq_by_id[src_id]
        if resolved_lang_pref == "Kannada":
            return faq["answer_kn"], faq["title_kn"], "Kannada"
        if resolved_lang_pref == "Kanglish":
            return faq.get("answer_kanglish") or faq["answer_en"], faq["title_en"], "Kanglish"
        return faq["answer_en"], faq["title_en"], "English"
    return msg["content"], msg.get("source_title", ""), msg["language"]


def _display_question_for_lang(question_text: str, msg: dict) -> str:
    """Translate preset FAQ questions live when the user switches Answer language."""
    src_id = msg.get("source_id")
    if (
        src_id
        and src_id in _PRESET_FAQ_QUESTIONS
        and question_text in _ALL_PRESET_TEXTS
        and resolved_lang_pref in LANG_CHOICES
    ):
        return _PRESET_FAQ_QUESTIONS[src_id][resolved_lang_pref]
    return question_text


def _render_assistant_meta(msg: dict, msg_idx: int, display_lang: str, display_title: str) -> None:
    conf_label = msg["confidence_label"]
    conf_score = msg["confidence_score"]
    engine = msg["engine_used"]

    with st.container(horizontal=True):
        if conf_label == "High":
            st.badge(f"{t('conf_high', resolved_lang_pref)} ({conf_score:.0%})", color="green", icon=":material/verified:")
        else:
            st.badge(f"{t('conf_low', resolved_lang_pref)} ({conf_score:.0%})", color="orange", icon=":material/priority_high:")
        st.badge(f"{t('lang_badge', resolved_lang_pref)}: {display_lang}", color="blue")
        st.badge(f"{t('engine_badge', resolved_lang_pref)}: {engine}", color="gray")

    src_id = msg.get("source_id")
    if src_id:
        st.caption(f"{t('approved_source', resolved_lang_pref)}: **{src_id} — {display_title}** ({msg['source_ref']})")
    else:
        st.caption(t("no_source", resolved_lang_pref))

    if msg.get("escalated"):
        ticket_code = msg.get("ticket_code", "")
        reason = msg.get("escalation_reason", "")
        st.warning(
            f"**{t('forwarded_staff', resolved_lang_pref)}**\n\n"
            + t("ticket_created_reason", resolved_lang_pref, code=ticket_code, reason=reason),
            icon="📨",
        )
    elif msg.get("user_query"):
        st.button(
            t("send_to_staff_anyway", resolved_lang_pref),
            key=f"manual_esc_{msg['id']}",
            on_click=_send_manual_escalation,
            args=(msg_idx,),
        )


messages = st.session_state.chat_messages
pairs: list[tuple[int, dict, int | None, dict | None]] = []
i = 0
while i < len(messages):
    if messages[i]["role"] == "user":
        if i + 1 < len(messages) and messages[i + 1]["role"] == "assistant":
            pairs.append((i, messages[i], i + 1, messages[i + 1]))
            i += 2
            continue
        pairs.append((i, messages[i], None, None))
    i += 1

for u_idx, u_msg, a_idx, a_msg in reversed(pairs):
    with st.container(border=True):
        display_q = _display_question_for_lang(u_msg["content"], a_msg or {})
        st.markdown(f"🎓 **{t('question_prefix', resolved_lang_pref)}:** {display_q}")
        if a_msg is not None and a_idx is not None:
            ans_text, ans_title, ans_lang = _display_answer_for_lang(a_msg)
            st.markdown(f"🏛️ **{t('answer_prefix', resolved_lang_pref)} ({ans_lang}):** {ans_text}")
            _render_assistant_meta(a_msg, a_idx, ans_lang, ans_title)
