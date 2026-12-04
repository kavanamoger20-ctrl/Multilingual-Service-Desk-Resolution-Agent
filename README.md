# Multilingual College Helpdesk Agent (TechSiege 2026)

A simple, safe college helpdesk prototype built for **TechSiege 2026** using **Python, Streamlit, SQLite**, and an optional **Gemini API** (with a built-in offline bilingual FAQ matcher so it always works even without internet or an API key).

> **Demo data notice:** All student names, IDs, notices, and certificates in this project are 100% made-up demo data. No real personal data or passwords are stored.

## What this app does
1. **English and Kannada helpdesk chat:** Answers student questions in English or Kannada (auto-detected or manually selected).
2. **Approved FAQs only + source citation:** Never invents answers. Every high-confidence reply comes directly from `faqs.json` and shows the FAQ ID and source document.
3. **Confidence score (High / Low):** Shows `High` or `Low` confidence on every answer.
4. **Automatic staff escalation:** Low-confidence questions or sensitive topics (such as ragging, harassment, or emergencies) are sent straight to the **Staff desk** with a ticket number (`ESC-2026-XXX`).
5. **Conversation history and audit trail:** Saves every chat message, escalation, and bonafide decision in SQLite (`helpdesk.db`), viewable and downloadable as CSV.
6. **Full workflow — Bonafide certificate request -> staff approval:** Students submit a request (`BON-2026-XXX`), staff approve or reject it, and approved requests generate a downloadable certificate (`CERT-BON-2026-XXX.txt`).

## Files in this folder
- `start_app.bat` — Double-click this on Windows to open the standalone Desktop App window.
- `desktop_app.py` — Opens the app inside its own native desktop window using `pywebview` (not inside a normal browser).
- `streamlit_app.py` — Main app setup, Student/Staff login gate, sidebar settings, and top navigation.
- `app_pages/login.py` — Passwordless demo Login and New User registration (generates unique `STU-2026-XXX` or `STAFF-2026-XXX` account IDs).
- `app_pages/helpdesk_chat.py` — Student chat screen (English & Kannada) + live staff-reply alerts.
- `app_pages/bonafide_workflow.py` — Bonafide request form, status table, and certificate download.
- `app_pages/my_tickets.py` — Student ticket tracker showing staff replies and bonafide status.
- `app_pages/staff_desk.py` — Staff screen to resolve escalations and approve/reject bonafide requests.
- `app_pages/history_audit.py` — Saved conversation history and timestamped audit trail.
- `app_pages/approved_faqs.py` — View and search all approved FAQs in `faqs.json`.
- `agent.py` — Language detection, sensitive-topic guard, approved-FAQ matching, and optional Gemini API grounding.
- `db.py` — SQLite database setup and read/write helpers (`helpdesk.db`).
- `faqs.json` — Approved English & Kannada FAQs (single source of truth).
- `tests/test_app.py` — Automated tests for agent logic, database, and all 5 Streamlit pages.
- `HACKATHON_GUIDE.md` — Team division, AI declaration log, 2-minute speeches, and judge Q&A.

## How to run the app
**Easy way (Standalone Desktop App Window — not in browser):**
Double-click `start_app.bat`, or run:
```text
python desktop_app.py
```

**Browser way (optional):**
```text
python -m streamlit run streamlit_app.py
```

## Optional: Using the free Gemini API
By default, the app uses the built-in **Local Bilingual FAQ Matcher** (no API key needed).
If you want to demo the **Gemini API** mode:
1. Get a free API key from Google AI Studio (do not paste it into any file).
2. Paste it into the **Optional Gemini API key** box in the app's left sidebar during your demo.
3. Even with Gemini enabled, Python still verifies that the returned FAQ ID exists in `faqs.json`, so it cannot make up unapproved answers.
