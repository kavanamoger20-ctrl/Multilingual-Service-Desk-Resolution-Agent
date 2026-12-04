"""Helpdesk chat page: multilingual query interface with selectable answer language."""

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

api_key = st.session_state.get("api_key", "")

st.caption(
    "Ask questions in **English**, **Kannada**, or **Kanglish**, and choose your preferred "
    "**Answer language** below. Approved answers appear immediately; unknown or sensitive queries go to Staff."
)

# Show ONLY unread staff replies/approvals; disappears once marked read or viewed in My Tickets
unread = get_student_unread_notifications(api_key)
unread_tickets = unread["tickets"]
unread_bonafides = unread["bonafides"]
if unread_tickets or unread_bonafides:
    lines: list[str] = []
    if unread_tickets:
        latest_t = unread_tickets[0]
        lines.append(
            f"📩 **Ticket {latest_t['ticket_code']}** ({latest_t['user_query']}): {latest_t['staff_reply']}"
        )
    if unread_bonafides:
        latest_b = unread_bonafides[0]
        lines.append(
            f"📜 **Bonafide {latest_b['request_code']}** — **{latest_b['status']}** ({latest_b['purpose']})"
        )
    total_unread = len(unread_tickets) + len(unread_bonafides)
    col_alert, col_dismiss = st.columns([5, 1], vertical_alignment="center")
    with col_alert:
        st.success(
            f"**New Staff update ({total_unread} unread)**\n\n" + "\n\n".join(lines),
            icon="🔔",
        )
    with col_dismiss:
        st.button(
            "✅ Mark as read",
            key="dismiss_unread_alerts_btn",
            width="stretch",
            on_click=mark_student_notifications_seen,
            args=(api_key,),
        )

lang_options = ["English", "Kannada", "Kanglish", "Auto (Match Question)"]
sidebar_pref = st.session_state.get("preferred_language", "English")
default_idx = lang_options.index(sidebar_pref) if sidebar_pref in lang_options else 0

selected_lang_label = st.radio(
    "🌐 Answer language",
    lang_options,
    index=default_idx,
    horizontal=True,
    key="chat_reply_lang",
)
resolved_lang_pref = "Auto" if selected_lang_label.startswith("Auto") else selected_lang_label

# Safe quick-query buttons formatted in the selected language (English by default, or Kannada/Kanglish)
SUGGESTIONS_BY_LANG = {
    "English": {
        "📚 Library timings": "What are the library timings and how many books can I borrow?",
        "📜 Bonafide process": "How do I apply for a Bonafide Certificate?",
        "🎓 Hall ticket": "When are hall tickets issued for semester exams?",
        "🚌 Bus pass": "How do I apply for a college bus pass?",
    },
    "Kannada": {
        "📚 Library timings": "ಗ್ರಂಥಾಲಯದ ಸಮಯ ಮತ್ತು ಎಷ್ಟು ಪುಸ್ತಕಗಳನ್ನು ಪಡೆಯಬಹುದು?",
        "📜 Bonafide process": "ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಹೇಗೆ ಪಡೆಯುವುದು?",
        "🎓 Hall ticket": "ಪರೀಕ್ಷೆಯ ಹಾಲ್ ಟಿಕೆಟ್ ಯಾವಾಗ ಸಿಗುತ್ತದೆ?",
        "🚌 Bus pass": "ಕಾಲೇಜು ಬಸ್ ಪಾಸ್ ಹೇಗೆ ಪಡೆಯುವುದು?",
    },
    "Kanglish": {
        "📚 Library timings": "Library timings yavaga mattu eshtu books borrow madbohudu?",
        "📜 Bonafide process": "Bonafide certificate hege apply madodu?",
        "🎓 Hall ticket": "Hall ticket yavaga sigutte?",
        "🚌 Bus pass": "Bus pass hege apply madodu?",
    },
}
SUGGESTIONS = SUGGESTIONS_BY_LANG.get(resolved_lang_pref, SUGGESTIONS_BY_LANG["English"])

quick_prompt = None
with st.container(horizontal=True, vertical_alignment="center"):
    for idx, (label, q_text) in enumerate(SUGGESTIONS.items()):
        if st.button(label, key=f"quick_topic_{idx}"):
            quick_prompt = q_text
    if st.session_state.chat_messages:
        if st.button("Clear chat", icon=":material/delete:", key="clear_chat_btn"):
            st.session_state.chat_messages = []
            st.rerun()

prompt = st.chat_input(
    placeholder="Ask your college question in English, Kannada, or Kanglish (e.g., What are the library timings?)..."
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


def _render_assistant_meta(msg: dict, msg_idx: int) -> None:
    conf_label = msg["confidence_label"]
    conf_score = msg["confidence_score"]
    lang = msg["language"]
    engine = msg["engine_used"]

    with st.container(horizontal=True):
        if conf_label == "High":
            st.badge(f"Confidence: High ({conf_score:.0%})", color="green", icon=":material/verified:")
        else:
            st.badge(f"Confidence: Low ({conf_score:.0%})", color="orange", icon=":material/priority_high:")
        st.badge(f"Language: {lang}", color="blue")
        st.badge(f"Engine: {engine}", color="gray")

    src_id = msg.get("source_id")
    if src_id:
        st.caption(f"Approved source: **{src_id} — {msg['source_title']}** ({msg['source_ref']})")
        if src_id in faq_by_id:
            faq_item = faq_by_id[src_id]
            with st.expander("🌐 Read this answer in English / ಕನ್ನಡ / Kanglish", expanded=False):
                st.markdown(f"**English:** {faq_item['answer_en']}")
                st.markdown(f"**ಕನ್ನಡ (Kannada):** {faq_item['answer_kn']}")
                st.markdown(f"**Kanglish:** {faq_item.get('answer_kanglish') or faq_item['answer_en']}")
    else:
        st.caption("Approved source: None (no high-confidence FAQ match)")

    if msg.get("escalated"):
        ticket_code = msg.get("ticket_code", "")
        reason = msg.get("escalation_reason", "")
        st.warning(
            f"**Forwarded to College Staff**\n\n"
            f"Ticket **{ticket_code}** created for Staff Desk review. Reason: {reason}",
            icon="📨",
        )
    elif msg.get("user_query"):
        st.button(
            "📨 Send this question to Staff anyway",
            key=f"manual_esc_{msg['id']}",
            on_click=_send_manual_escalation,
            args=(msg_idx,),
        )


# Group into (user, assistant) pairs and display newest exchange FIRST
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
        with st.chat_message("user", avatar="🎓"):
            st.markdown(u_msg["content"])
        if a_msg is not None and a_idx is not None:
            with st.chat_message("assistant", avatar="🏛️"):
                st.markdown(a_msg["content"])
                _render_assistant_meta(a_msg, a_idx)
