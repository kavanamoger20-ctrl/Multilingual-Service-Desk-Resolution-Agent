"""Approved FAQs knowledge base viewer backed by SQLite."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import get_approved_faqs

st.caption(
    "Single source of truth stored in SQLite (`approved_faqs`, marked Sample/Mock Data). "
    "The agent answers only from these approved English, Kannada, and Kanglish entries."
)

faqs = get_approved_faqs()

search = st.text_input(
    "🔍 Search approved FAQs",
    placeholder="Search by keyword (e.g., library, bus, ಬೋನಾಫೈಡ್, timings)...",
    key="faq_search",
)

filtered_faqs = faqs
if search.strip():
    q = search.strip().lower()
    filtered_faqs = [
        f
        for f in faqs
        if q in f["id"].lower()
        or q in f["category"].lower()
        or q in f["title_en"].lower()
        or q in f["answer_en"].lower()
        or q in f.get("answer_kanglish", "").lower()
        or search.strip() in f["title_kn"]
        or search.strip() in f["answer_kn"]
    ]

summary_df = pd.DataFrame(
    [
        {
            "FAQ ID": f["id"],
            "Category": f["category"],
            "Title (English)": f["title_en"],
            "Title (Kannada)": f["title_kn"],
            "Approved Source": f["source"],
        }
        for f in filtered_faqs
    ]
)

st.dataframe(summary_df, hide_index=True)

st.subheader("📖 Full Multilingual FAQ Entries")
for faq in filtered_faqs:
    with st.container(border=True):
        st.markdown(f"**{faq['id']} — {faq['title_en']} / {faq['title_kn']}**")
        st.caption(f"Category: {faq['category']} | Source: {faq['source']}")
        c_en, c_kn, c_kg = st.columns(3)
        with c_en:
            st.markdown("**English answer**")
            st.write(faq["answer_en"])
        with c_kn:
            st.markdown("**Kannada answer (ಕನ್ನಡ)**")
            st.write(faq["answer_kn"])
        with c_kg:
            st.markdown("**Kanglish answer**")
            st.write(faq.get("answer_kanglish") or faq["answer_en"])
