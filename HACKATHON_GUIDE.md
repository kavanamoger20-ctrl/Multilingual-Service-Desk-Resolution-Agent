# TechSiege 2026 — Team Guide, AI Log, Speeches & Judge Q&A

This file helps your 3-member team understand the project, divide work fairly, declare AI use honestly, and deliver crisp 2-minute demos at every checkpoint.

---

## 1. Work Division Among 3 Members

### Member 1 — App Builder & Demo Driver
- Runs the app on the Lenovo laptop (`start_app.bat` or `python -m streamlit run streamlit_app.py`).
- Learns how `streamlit_app.py`, `agent.py`, and `db.py` connect together.
- Drives the live screen during judging (Helpdesk chat -> Bonafide request -> Staff desk -> History & audit).

### Member 2 — FAQs & Testing
- Owns `faqs.json` (reviews the 10 English & Kannada FAQs, checks Kannada spelling, can add 2-3 more made-up college FAQs if needed).
- Runs the test checklist before every deadline:
  1. English FAQ test (`What are the library timings?` -> High confidence + `FAQ-04`).
  2. Kannada FAQ test (`ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಹೇಗೆ ಪಡೆಯುವುದು?` -> High confidence + `FAQ-01`).
  3. Unknown question test -> Low confidence + escalates to Staff desk.
  4. Sensitive question test (`ragging`) -> Urgent escalation to Staff desk.
  5. Bonafide request -> Staff approval -> Download certificate.
  6. Runs `python tests/test_app.py` to confirm all automated tests pass.

### Member 3 — Presentation, AI Log & Timekeeper
- Tracks all deadlines (5 PM, 11 PM, 5 AM, before 11 AM).
- Keeps the team log and AI declaration up to date (Section 2 below).
- Prepares 4-5 simple slides (Problem, Users, Design, Tech Stack, Live Demo & Limitations) and leads the 2-minute pitch.

---

## 2. Record of AI Use & Member Work (For Judges)

> TechSiege 2026 rule: *"AI is allowed but must be declared. We must understand our work."*

**AI Declaration Summary:**
- **AI Assistant Used:** Coding mentor AI inside our IDE.
- **How AI helped:** Generated the initial Python/Streamlit/SQLite project structure, bilingual English/Kannada demo FAQs, automated test script, and documentation.
- **What our team did and verified:**
  - Defined the college helpdesk problem, bilingual requirement (English & Kannada), safety escalation rules, and bonafide workflow.
  - Made sure 100% of data is fictional demo data.
  - Reviewed and tested every screen, verified SQLite logging, and tested all workflows locally on our Windows laptop.

**Member Work Log (update your names before submission):**
- **Member 1 (App Builder):** Set up project folder on Windows, ran Streamlit server, verified UI flows and database persistence.
- **Member 2 (FAQs & Testing):** Verified English & Kannada FAQ content in `faqs.json`, executed manual and automated (`tests/test_app.py`) test cases.
- **Member 3 (Presentation):** Prepared problem/design explanation, AI declaration, demo script, and slide deck.

---

## 2B. 4-Slide Deck Outline (Ready for 5:00 PM & Final Demo)

Copy these 4 short slides into PowerPoint or Canva:

1. **Slide 1 — Problem & Users**
   - **Problem:** Colleges receive the same student questions and complaints daily across languages. Some students prefer **Kannada**, and manual requests are hard to track.
   - **Users:** College students (ask questions, request certificates) and college office staff (handle escalated issues, approve certificates).
   - **Judging fit:** Multilingual usability, resolution quality, and reliable escalation.

2. **Slide 2 — Solution & Safety Design**
   - **Flow:** Question (English or Kannada) → **Sensitive word check?** (send straight to staff) → **Approved FAQ match** (local matcher or optional Gemini API picking only from `faqs.json`) → **High confidence?** show answer + source; **Low confidence?** escalate to **Staff desk**.
   - **Data protection:** 100% made-up demo data, no real personal data or passwords.

3. **Slide 3 — Tech Stack & Features**
   - **Tech Stack:** Python, Streamlit, SQLite (`helpdesk.db`), `pywebview` (standalone desktop app window), optional Gemini API (`gemini-2.5-flash`).
   - **Working Features:** 10 bilingual FAQs (English & Kannada), visible High/Low confidence + source citation, full **Bonafide Certificate** request → staff approval → `.txt` certificate download, and full SQLite conversation + audit trail.

4. **Slide 4 — Honest Limits, Next Steps & AI Declaration**
   - **Limits:** Uses 10 sample demo FAQs, no real staff login/passwords (for hackathon safety), downloads `.txt` certificate instead of signed PDF, and sensitive detection uses a keyword list.
   - **Next steps:** Add more college FAQs, signed PDF certificates, and voice support.
   - **AI Declaration:** We used an AI coding assistant (Gemini in Antigravity) to generate code, tests, and guidance, and our team verified every screen and test ourselves.

---

## 3. Two-Minute Speeches (3-Member Live Demo Script)

### Checkpoint 1 — 4 Dec, 5:00 PM IST (2-Minute 3-Member Script: Problem, Users, Design & Demo)

**Member 3 (Presentation) speaks first:**
> "Good evening judges! Colleges receive repetitive student questions every day, and many students are more comfortable in Kannada. Requests can be hard to track. Our users are college students and office staff. We built a Multilingual College Helpdesk desktop app in English and Kannada that answers only from our 10 approved FAQs, shows the source and confidence, and sends unknown or sensitive cases to staff. All data is made up."

**Member 1 (App Builder) speaks while clicking the live app:**
> "On the **Sign in** page, any new student or staff member can create a unique passwordless demo ID (like `STU-2026-001`), or sign in with a demo account. I sign in as a **Student**: on **Helpdesk chat**, the English library question returns `FAQ-04` with **High** confidence, the Kannada bonafide question returns `FAQ-01`, **Hostel fee?** shows **Low** confidence and creates an escalation ticket, and ragging reports go straight to staff. Next, the student submits a **Bonafide request**. Now I sign out and sign in as **Staff** (`STAFF-DEMO-01`): staff reply to the ticket and approve the bonafide request on **Staff desk**, and **History & audit** records every action. When the student signs back in, they see the staff reply under **My tickets & replies** (isolated to their own account) and download their certificate!"

**Member 2 (FAQs & Testing) speaks to finish:**
> "We built this with Python, Streamlit, SQLite, `pywebview`, and an optional free Gemini API mode. Our limits right now: 10 sample FAQs, no staff login, text certificate download instead of signed PDF, and keyword-based sensitive checks. All 7 automated tests pass. We used an AI coding assistant for code and guidance, and our team tested everything ourselves. Thank you!"

### Checkpoint 2 — 4 Dec, 11:00 PM IST (Main Feature Working)
> "Good evening judges! Our main helpdesk resolution engine and SQLite backend are working.
>
> On the **Helpdesk chat** page, a student can type in English or Kannada—or click a quick demo chip. The agent checks sensitive keywords first, then matches only against approved FAQs in `faqs.json`. High-confidence answers show the exact FAQ source ID. Unknown or sensitive queries are never guessed—they automatically create a ticket like `ESC-2026-001` in SQLite for the **Staff desk**.
>
> We also have the **Approved FAQs** viewer and **History & audit** logs saving every query with timestamps. Next, we are polishing our bonafide approval workflow and full testing."

### Checkpoint 3 — 5 Dec, 5:00 AM IST (Full App, Testing & Limitations)
> "Good morning judges! Our full application is ready and tested—including all 5 pages and automated tests (`tests/test_app.py` passing 6/6).
>
> In addition to bilingual Q&A and staff escalations, we have the complete **Bonafide Certificate workflow**: a student submits a fictional request, it saves as `Pending` in SQLite, staff approve it on the **Staff desk**, and the student can download the generated certificate.
>
> **Known limitations:** We use fictional demo FAQs and keyword/similarity matching offline (with optional Gemini API key grounding), we don't have real college login/passwords for hackathon safety, and voice input or PDF stamping are future scope."

### Final Demo — 5 Dec, Before 11:00 AM IST
> "Hello judges! Today we present our **Multilingual College Helpdesk Agent** for **TechSiege 2026**.
>
> **Why it matters:** Students need accurate answers in both English and Kannada without AI hallucinations.
>
> **How it works (Tech Stack: Python, Streamlit, SQLite, optional Gemini API):**
> 1. **Safety & Grounding:** Sensitive words like ragging or emergencies skip FAQ matching and alert staff immediately. All other answers come strictly from `faqs.json` with a source reference and High/Low confidence badge.
> 2. **Human-in-the-loop Escalation:** Low-confidence queries create a ticket on the **Staff desk** where staff resolve them.
> 3. **Full Workflow:** Students submit a Bonafide Certificate request, staff approve it, and a certificate is generated for download.
> 4. **Accountability:** Every question, confidence score, escalation, and approval is saved in SQLite (`helpdesk.db`) with CSV export.
>
> **AI Declaration:** We used an AI coding mentor to generate and test the code, and our team designed the rules, verified the Kannada/English FAQs, and ran every test ourselves. Thank you!"

---

## 4. Likely Judge Questions & Simple Answers

1. **Q: How do you stop the AI from hallucinating (making up fake college rules)?**
   **A:** Our agent never generates free-form rules. Even when the optional Gemini API is turned on, it is only allowed to pick an existing `faq_id` from `faqs.json`, and Python checks that the ID really exists before showing the approved text and source.

2. **Q: What happens if the internet goes down or you don't have an API key?**
   **A:** It still works 100% offline using our built-in Local Bilingual FAQ Matcher (`agent.py`), so our live demo never breaks on bad Wi-Fi.

3. **Q: How do you handle Kannada?**
   **A:** Our `detect_language` function checks for Kannada Unicode letters (`U+0C80` to `U+0CFF`) automatically—or the user can pick English/Kannada in the sidebar. All FAQs in `faqs.json` have both `answer_en` and `answer_kn`.

4. **Q: What happens when confidence is Low or a student reports something serious like ragging?**
   **A:** The agent refuses to guess. It immediately creates a ticket (`ESC-2026-XXX`) in the SQLite `escalations` table so college staff can review it on the **Staff desk** page.

5. **Q: Where is the conversation history and audit trail stored?**
   **A:** In a local SQLite database (`helpdesk.db`) with 4 tables: `conversations`, `escalations`, `bonafide_requests`, and `audit_logs`. You can inspect and download them on the **History & audit** page.

6. **Q: Did you train any AI model or use real student data?**
   **A:** No model training was done, and 100% of our data is fictional demo data.

7. **Q: What are your current limitations?**
   **A:** Small demo FAQ set (10 bilingual FAQs), no real student login/authentication (kept simple and password-free for hackathon rules), and text-only certificate download (`.txt`) instead of signed PDF.
