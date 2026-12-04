"""Automated tests for agent logic, backend auth/privacy/API keys, and Streamlit UI pages."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from streamlit.testing.v1 import AppTest

import agent
import backend
import db
import notifier
import privacy

ROOT_APP = str(ROOT_DIR / "streamlit_app.py")


class TestCollegeHelpdesk(unittest.TestCase):
    def test_agent_english_faq_high_confidence(self) -> None:
        res = agent.resolve_query("What are the library timings?")
        self.assertEqual(res.language, "English")
        self.assertEqual(res.confidence_label, "High")
        self.assertEqual(res.source_id, "FAQ-04")
        self.assertFalse(res.escalated)

    def test_agent_kannada_faq_high_confidence(self) -> None:
        res = agent.resolve_query("ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಹೇಗೆ ಪಡೆಯುವುದು?")
        self.assertEqual(res.language, "Kannada")
        self.assertEqual(res.confidence_label, "High")
        self.assertEqual(res.source_id, "FAQ-01")
        self.assertFalse(res.escalated)

    def test_agent_low_confidence_escalates(self) -> None:
        res = agent.resolve_query("What is the secret home wifi password of the principal?")
        self.assertEqual(res.confidence_label, "Low")
        self.assertTrue(res.escalated)
        self.assertEqual(res.source_id, "")

    def test_agent_sensitive_escalates_immediately(self) -> None:
        res = agent.resolve_query("I want to report ragging in hostel")
        self.assertTrue(res.escalated)
        self.assertEqual(res.priority, "Urgent - Sensitive")

    def test_agent_kanglish_and_rephrased_and_expanded_safety(self) -> None:
        # Kanglish FAQ detection and reply
        kg = agent.resolve_query("Library timings yavaga mattu eshtu books borrow madbohudu?")
        self.assertEqual(kg.language, "Kanglish")
        self.assertEqual(kg.confidence_label, "High")
        self.assertEqual(kg.source_id, "FAQ-04")
        self.assertFalse(kg.escalated)

        # Expanded FAQ (FAQ-11) and fixed Hostel Timings (FAQ-06)
        rev = agent.resolve_query("How do I apply for answer script revaluation?")
        self.assertEqual(rev.confidence_label, "High")
        self.assertEqual(rev.source_id, "FAQ-11")

        hostel_time = agent.resolve_query("What are the hostel timings?")
        self.assertEqual(hostel_time.confidence_label, "High")
        self.assertEqual(hostel_time.source_id, "FAQ-06")

        # Fee dispute & medical emergency sensitive escalation
        fee_disp = agent.resolve_query("I have a fee dispute because I was double charged")
        self.assertTrue(fee_disp.escalated)
        self.assertEqual(fee_disp.priority, "Urgent - Sensitive")

        med = agent.resolve_query("Student fainted in lab, medical emergency")
        self.assertTrue(med.escalated)
        self.assertEqual(med.priority, "Urgent - Sensitive")

    def test_pii_masking_and_sqlite_faq_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            test_db = Path(tmp) / "privacy_test.db"
            db.init_db(test_db)

            # SQLite approved_faqs synced (14 entries)
            faqs = db.load_approved_faqs_from_db(test_db)
            self.assertGreaterEqual(len(faqs), 14)

            # PII masking utility
            masked = privacy.mask_pii("Call 9876543210, roll no 4AL22CS045, email kiran@alvas.edu")
            self.assertNotIn("9876543210", masked)
            self.assertNotIn("4AL22CS045", masked)
            self.assertIn("k***@alvas.edu", masked)

            # Sensitive query gets redacted in general audit/history while Staff Desk receives it
            _, stu_key = backend.register_account(
                display_name="Kiran Kumar",
                username_or_email="kiran@alvas.edu",
                password="password123",
                confirm_password="password123",
                role="Student",
                department="Computer Science",
                db_path=test_db,
            )
            _, staff_key = backend.register_account(
                display_name="Office Staff",
                username_or_email="staff@alvas.edu",
                password="password123",
                confirm_password="password123",
                role="Staff",
                department="Administration",
                db_path=test_db,
            )
            backend.process_student_question(
                api_key=stu_key,
                session_id="SES-PRIV",
                query_text="I want to report ragging, call 9876543210",
                db_path=test_db,
            )
            hist = backend.get_staff_history_and_audit(staff_key, db_path=test_db)
            self.assertIn("REDACTED", hist["conversations"][0]["user_query"])
            self.assertNotIn("9876543210", hist["conversations"][0]["user_query"])
            self.assertEqual(hist["conversations"][0]["student_email"], "k***@alvas.edu")

    def test_agent_all_demo_suggestion_chips(self) -> None:
        r1 = agent.resolve_query("What are the library timings and how many books can I borrow?")
        self.assertEqual(r1.confidence_label, "High")
        self.assertEqual(r1.source_id, "FAQ-04")

        r2 = agent.resolve_query("ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ ಹೇಗೆ ಪಡೆಯುವುದು?")
        self.assertEqual(r2.language, "Kannada")
        self.assertEqual(r2.confidence_label, "High")
        self.assertEqual(r2.source_id, "FAQ-01")

        r3 = agent.resolve_query("What is the hostel fee?")
        self.assertEqual(r3.confidence_label, "Low")
        self.assertTrue(r3.escalated)

        r4 = agent.resolve_query("I want to report a ragging incident in the hostel.")
        self.assertTrue(r4.escalated)
        self.assertEqual(r4.priority, "Urgent - Sensitive")

    def test_backend_unique_api_keys_privacy_and_staff_connection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            test_db = Path(tmp) / "test.db"
            db.init_db(test_db)

            stu1, key1 = backend.register_account(
                display_name="Kiran Kumar",
                username_or_email="kiran@alvas.edu",
                password="password123",
                confirm_password="password123",
                role="Student",
                department="Computer Science",
                db_path=test_db,
            )
            stu2, key2 = backend.register_account(
                display_name="Meera Shetty",
                username_or_email="meera@alvas.edu",
                password="password123",
                confirm_password="password123",
                role="Student",
                department="Electronics",
                db_path=test_db,
            )
            staff1, staff_key = backend.register_account(
                display_name="Ramesh Rao",
                username_or_email="ramesh.staff@alvas.edu",
                password="staffpass123",
                confirm_password="staffpass123",
                role="Staff",
                department="Administration",
                db_path=test_db,
            )

            # Unique API keys per user & safe profile omits secrets/internal IDs
            self.assertEqual(len({key1, key2, staff_key}), 3)
            self.assertNotIn("account_id", stu1)
            self.assertNotIn("password_hash", stu1)

            # Wrong password fails
            with self.assertRaises(backend.AuthError):
                backend.login_account(
                    username_or_email="kiran@alvas.edu",
                    password="wrongpassword",
                    expected_role="Student",
                    db_path=test_db,
                )

            # Student cannot access Staff endpoint
            with self.assertRaises(backend.ForbiddenError):
                backend.get_staff_overview(key1, db_path=test_db)

            # Submitting the same pending question or bonafide multiple times deduplicates to 1 row
            q_res = backend.process_student_question(
                api_key=key1,
                session_id="SES-001",
                query_text="What is the hostel fee?",
                db_path=test_db,
            )
            q_res_dup1 = backend.process_student_question(
                api_key=key1,
                session_id="SES-001",
                query_text="What is the hostel fee?",
                db_path=test_db,
            )
            q_res_dup2 = backend.escalate_question_to_staff(
                api_key=key1,
                session_id="SES-001",
                language="English",
                query_text="What is the hostel fee?",
                db_path=test_db,
            )
            self.assertTrue(q_res["escalated"])
            self.assertEqual(q_res["ticket_code"], q_res_dup1["ticket_code"])
            self.assertEqual(q_res["ticket_code"], q_res_dup2)

            bon_code = backend.submit_bonafide_request(
                api_key=key1,
                semester="4th Semester",
                purpose="Scholarship",
                language="English",
                db_path=test_db,
            )
            bon_code_dup = backend.submit_bonafide_request(
                api_key=key1,
                semester="4th Semester",
                purpose="Scholarship",
                language="English",
                db_path=test_db,
            )
            self.assertEqual(bon_code, bon_code_dup)

            # Staff receives only 1 pending escalation and 1 pending bonafide
            overview = backend.get_staff_overview(staff_key, db_path=test_db)
            self.assertEqual(len(overview["escalations"]), 1)
            self.assertEqual(overview["escalations"][0]["student_email"], "kiran@alvas.edu")
            self.assertEqual(len(overview["bonafides"]), 1)
            self.assertEqual(overview["bonafides"][0]["student_name"], "Kiran Kumar")

            backend.resolve_escalation_as_staff(
                api_key=staff_key,
                ticket_code=q_res["ticket_code"],
                staff_reply="Hostel fee is Rs. 45,000 per year.",
                db_path=test_db,
            )
            cert_code = backend.review_bonafide_as_staff(
                api_key=staff_key,
                request_code=bon_code,
                decision="Approved",
                staff_remark="Verified",
                db_path=test_db,
            )
            self.assertEqual(cert_code, f"CERT-{bon_code}")
            updated_overview = backend.get_staff_overview(staff_key, db_path=test_db)
            self.assertIn("ramesh.staff@alvas.edu", updated_overview["escalations"][0]["reviewed_by"])
            self.assertIn("ramesh.staff@alvas.edu", updated_overview["bonafides"][0]["reviewed_by"])

            # Student 1 has unread notifications + email notifications logged for both actions
            unread = backend.get_student_unread_notifications(key1, db_path=test_db)
            self.assertEqual(len(unread["tickets"]), 1)
            self.assertEqual(len(unread["bonafides"]), 1)

            hist_emails = backend.get_staff_history_and_audit(staff_key, db_path=test_db)["email_notifications"]
            self.assertEqual(len(hist_emails), 2)
            self.assertEqual(hist_emails[0]["recipient_email"], "k***@alvas.edu")

            # After student views/marks notifications as seen, unread alerts disappear
            backend.mark_student_notifications_seen(key1, db_path=test_db)
            unread_after = backend.get_student_unread_notifications(key1, db_path=test_db)
            self.assertEqual(len(unread_after["tickets"]), 0)
            self.assertEqual(len(unread_after["bonafides"]), 0)

            # Student 1 still sees reply in My Tickets; Student 2 sees nothing (strict privacy isolation)
            stu1_data = backend.get_student_tickets_and_bonafides(key1, db_path=test_db)
            stu2_data = backend.get_student_tickets_and_bonafides(key2, db_path=test_db)
            self.assertEqual(len(stu1_data["escalations"]), 1)
            self.assertEqual(stu1_data["escalations"][0]["staff_reply"], "Hostel fee is Rs. 45,000 per year.")
            self.assertEqual(len(stu2_data["escalations"]), 0)
            self.assertEqual(len(stu2_data["bonafides"]), 0)

            # Clear escalation flow: cleared question leaves active queue yet stays in DB history
            q2 = backend.process_student_question(
                api_key=key1,
                session_id="SES-001",
                query_text="Can I park my bike near Block Z?",
                db_path=test_db,
            )
            backend.clear_escalation_as_staff(
                api_key=staff_key,
                ticket_code=q2["ticket_code"],
                db_path=test_db,
            )
            after_clear = backend.get_staff_overview(staff_key, db_path=test_db)
            pending_after_clear = [
                e for e in after_clear["escalations"] if e["status"] == "Pending Staff Review"
            ]
            self.assertEqual(len(pending_after_clear), 0)
            hist_after_clear = backend.get_staff_history_and_audit(staff_key, db_path=test_db)
            self.assertEqual(len(hist_after_clear["escalations"]), 2)
            self.assertTrue(any(e["status"] == "Cleared by Staff" for e in hist_after_clear["escalations"]))

            # Logout revokes API key and fresh login issues a new unique key
            backend.logout_account(key1, db_path=test_db)
            with self.assertRaises(backend.ForbiddenError):
                backend.get_student_tickets_and_bonafides(key1, db_path=test_db)

            _, rotated_key = backend.login_account(
                username_or_email="kiran@alvas.edu",
                password="password123",
                expected_role="Student",
                db_path=test_db,
            )
            self.assertNotEqual(rotated_key, key1)
            self.assertEqual(len(backend.get_student_tickets_and_bonafides(rotated_key, db_path=test_db)["escalations"]), 2)

    def test_streamlit_fullstack_auth_privacy_and_staff_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            test_db = Path(tmp) / "ui_test.db"
            with patch.object(db, "DB_PATH", test_db):
                # 1. Opens strictly on Login-only screen (2 top pages: Student Login, Staff Login)
                at = AppTest.from_file(ROOT_APP, default_timeout=15).run()
                self.assertFalse(at.exception)
                self.assertEqual(len(at.chat_input), 0)
                self.assertFalse(any("demo" in (b.key or "").lower() for b in at.button))

                # 2. Click bottom Register button on Student Login to open Registration view
                at.button(key="student_go_register_btn").click().run()
                self.assertFalse(at.exception)
                at.text_input(key="student_signup_name").set_value("Kiran Kumar")
                at.text_input(key="student_signup_email").set_value("kiran@alvas.edu")
                at.text_input(key="student_signup_password").set_value("secret123")
                at.text_input(key="student_signup_confirm_password").set_value("secret123")
                at.button(key="student_submit_signup_btn").click().run()
                self.assertFalse(at.exception)
                self.assertEqual(at.session_state["current_user"]["email"], "kiran@alvas.edu")
                self.assertTrue(at.session_state["api_key"].startswith("alvas_ak_"))

                # 3. Click Library timings button (default English) -> replies in English; switchable to Kannada/Kanglish
                self.assertFalse(any("ragging" in (b.label or "").lower() for b in at.button))
                at.button(key="quick_topic_0").click().run()
                self.assertFalse(at.exception)
                self.assertTrue(any("The Central Library is open" in m.value for m in at.markdown))

                at.radio(key="chat_reply_lang").set_value("Kannada")
                at.button(key="quick_topic_0").click().run()
                self.assertFalse(at.exception)
                self.assertTrue(any("ಕೇಂದ್ರ ಗ್ರಂಥಾಲಯವು" in m.value for m in at.markdown))

                # Student asks out-of-scope question -> escalates to Staff
                at.chat_input[0].set_value("What is the hostel fee?").run()
                self.assertFalse(at.exception)
                self.assertTrue(bool(at.warning))

                # 4. Student submits bonafide request in preferred language (English)
                at.switch_page("app_pages/bonafide_workflow.py").run()
                self.assertFalse(at.exception)
                at.text_input(key="bon_purpose").set_value("Passport verification")
                at.button(key="submit_bonafide_btn").click().run()
                self.assertFalse(at.exception)
                self.assertTrue(bool(at.success))

                # 5. Student signs out -> switches to Staff Login and clicks Register button
                at.sidebar.button(key="sign_out_btn").click().run()
                self.assertFalse(at.exception)
                self.assertIsNone(at.session_state["current_user"])

                at.switch_page("app_pages/staff_login.py").run()
                self.assertFalse(at.exception)
                at.button(key="staff_go_register_btn").click().run()
                self.assertFalse(at.exception)
                at.text_input(key="staff_signup_name").set_value("Office Admin")
                at.text_input(key="staff_signup_email").set_value("admin@alvas.edu")
                at.text_input(key="staff_signup_password").set_value("adminpass1")
                at.text_input(key="staff_signup_confirm_password").set_value("adminpass1")
                at.button(key="staff_submit_signup_btn").click().run()
                self.assertFalse(at.exception)
                self.assertEqual(at.session_state["current_user"]["role"], "Staff")

                # 6. Staff receives student's ticket & bonafide request, replies, and approves
                at.text_input(key="staff_esc_reply").set_value("Hostel fee is Rs. 45,000 per year.")
                at.button(key="resolve_esc_btn").click().run()
                self.assertFalse(at.exception)
                at.button(key="approve_bon_btn").click().run()
                self.assertFalse(at.exception)

                at.switch_page("app_pages/history_audit.py").run()
                self.assertFalse(at.exception)
                self.assertGreaterEqual(len(at.dataframe), 2)

                at.switch_page("app_pages/approved_faqs.py").run()
                self.assertFalse(at.exception)
                self.assertGreaterEqual(len(at.dataframe), 1)

                # 7. Staff signs out; returning student logs in on Student Login page
                at.sidebar.button(key="sign_out_btn").click().run()
                self.assertFalse(at.exception)
                at.text_input(key="student_login_email").set_value("kiran@alvas.edu")
                at.text_input(key="student_login_password").set_value("secret123")
                at.button(key="student_submit_login_btn").click().run()
                self.assertFalse(at.exception)
                self.assertEqual(at.session_state["current_user"]["email"], "kiran@alvas.edu")

                # Student logs back in -> sees unread green alert -> views My Tickets -> alert auto-clears
                at.switch_page("app_pages/helpdesk_chat.py").run()
                self.assertFalse(at.exception)
                self.assertTrue(any("New Staff update" in s.value for s in at.success))

                at.switch_page("app_pages/my_tickets.py").run()
                self.assertFalse(at.exception)
                self.assertTrue(
                    any("Hostel fee is Rs. 45,000 per year." in s.value for s in at.success)
                )

                # Returning to Helpdesk Chat after checking My Tickets: green banner is gone
                at.switch_page("app_pages/helpdesk_chat.py").run()
                self.assertFalse(at.exception)
                self.assertFalse(any("New Staff update" in s.value for s in at.success))

                # 8. Second student registers via bottom Register button and CANNOT see Kiran's replies
                at.sidebar.button(key="sign_out_btn").click().run()
                at.button(key="student_go_register_btn").click().run()
                at.text_input(key="student_signup_name").set_value("Ananya Rao")
                at.text_input(key="student_signup_email").set_value("ananya@alvas.edu")
                at.text_input(key="student_signup_password").set_value("ananya123")
                at.text_input(key="student_signup_confirm_password").set_value("ananya123")
                at.button(key="student_submit_signup_btn").click().run()
                self.assertFalse(at.exception)

                at.switch_page("app_pages/my_tickets.py").run()
                self.assertFalse(at.exception)
                self.assertFalse(
                    any("Hostel fee is Rs. 45,000 per year." in s.value for s in at.success)
                )

    def test_cross_role_login_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            test_db = Path(tmp) / "cross_role_test.db"
            db.init_db(test_db)
            backend.register_account(
                display_name="Staff User",
                username_or_email="staff1@alvas.edu",
                password="password123",
                confirm_password="password123",
                role="Staff",
                department="Administration",
                db_path=test_db,
            )
            backend.register_account(
                display_name="Student User",
                username_or_email="student1@alvas.edu",
                password="password123",
                confirm_password="password123",
                role="Student",
                department="Computer Science",
                db_path=test_db,
            )

            with patch.object(db, "DB_PATH", test_db):
                at_stu = AppTest.from_file(ROOT_APP, default_timeout=15).run()
                at_stu.text_input(key="student_login_email").set_value("staff1@alvas.edu")
                at_stu.text_input(key="student_login_password").set_value("password123")
                at_stu.button(key="student_submit_login_btn").click().run()
                self.assertFalse(at_stu.exception)
                self.assertIsNone(at_stu.session_state["current_user"])
                self.assertTrue(bool(at_stu.warning))

                at_staff = AppTest.from_file(ROOT_APP, default_timeout=15).run()
                at_staff.switch_page("app_pages/staff_login.py").run()
                at_staff.text_input(key="staff_login_email").set_value("student1@alvas.edu")
                at_staff.text_input(key="staff_login_password").set_value("password123")
                at_staff.button(key="staff_submit_login_btn").click().run()
                self.assertFalse(at_staff.exception)
                self.assertIsNone(at_staff.session_state["current_user"])
                self.assertTrue(bool(at_staff.warning))

    def test_smtp_email_notification_delivery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            test_db = Path(tmp) / "smtp_test.db"
            db.init_db(test_db)
            with patch("notifier.smtplib.SMTP") as mock_smtp:
                res = notifier.send_email_notification(
                    recipient_email="student@alvas.edu",
                    recipient_name="Kiran",
                    event_type="BONAFIDE_APPROVED",
                    target_code="BON-2026-001",
                    subject="Bonafide Approved",
                    body="Your bonafide request is approved.",
                    smtp_config={
                        "host": "smtp.gmail.com",
                        "port": "587",
                        "user": "office@alvas.edu",
                        "password": "app-password-demo",
                    },
                    db_path=test_db,
                )
                self.assertEqual(res["delivery_status"], "Sent via SMTP")
                mock_smtp.return_value.__enter__.return_value.send_message.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
