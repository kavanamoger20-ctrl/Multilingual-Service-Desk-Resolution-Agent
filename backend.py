"""Full-stack backend service layer: authentication, unique API keys, privacy, and workflows."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from pathlib import Path
from typing import Any

from agent import AgentResult, load_faqs, resolve_query
from db import get_connection, log_audit, now_str
from notifier import send_email_notification
from privacy import mask_email, mask_pii, sanitize_for_audit


class AuthError(ValueError):
    """Raised when registration or login credentials are invalid."""


class ForbiddenError(PermissionError):
    """Raised when an API key is missing, expired, or lacks role permission."""


def _hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return digest.hex(), salt.hex()


def _verify_password(password: str, salt_hex: str, expected_hash: str) -> bool:
    if not salt_hex or not expected_hash:
        return False
    candidate_hash, _ = _hash_password(password, salt_hex)
    return hmac.compare_digest(candidate_hash, expected_hash)


def _hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def _generate_unique_api_key() -> tuple[str, str]:
    raw_key = f"alvas_ak_{secrets.token_urlsafe(32)}"
    return raw_key, _hash_api_key(raw_key)


def _safe_user(row: Any) -> dict[str, Any]:
    """Return user profile fields without exposing secrets or internal hashes."""
    return {
        "id": row["id"],
        "email": row["email"],
        "display_name": row["display_name"],
        "role": row["role"],
        "department": row["department"],
        "created_at": row["created_at"],
    }


def _next_code(conn: Any, table: str, column: str, prefix: str) -> str:
    cur = conn.execute(f"SELECT COUNT(*) FROM {table}")
    seq = int(cur.fetchone()[0]) + 1
    while True:
        candidate = f"{prefix}-{seq:03d}"
        exists = conn.execute(
            f"SELECT 1 FROM {table} WHERE {column} = ?", (candidate,)
        ).fetchone()
        if not exists:
            return candidate
        seq += 1


def register_account(
    *,
    display_name: str,
    username_or_email: str,
    password: str,
    confirm_password: str,
    role: str,
    department: str,
    db_path: Path | None = None,
) -> tuple[dict[str, Any], str]:
    """Register a new Student or Staff user, returning (safe_user, unique_api_key)."""
    clean_name = display_name.strip()
    clean_email = username_or_email.strip().lower()
    clean_role = "Staff" if role == "Staff" else "Student"
    clean_dept = department.strip() or "General"

    if not clean_name:
        raise AuthError("Please enter your full name.")
    if len(clean_email) < 3 or " " in clean_email:
        raise AuthError("Please enter a valid email or username (at least 3 characters, no spaces).")
    if len(password) < 6:
        raise AuthError("Password must be at least 6 characters long.")
    if password != confirm_password:
        raise AuthError("Passwords do not match.")

    pw_hash, pw_salt = _hash_password(password)
    raw_api_key, api_key_hash = _generate_unique_api_key()
    now = now_str()

    with get_connection(db_path) as conn:
        taken = conn.execute(
            "SELECT 1 FROM accounts WHERE LOWER(email) = LOWER(?)",
            (clean_email,),
        ).fetchone()
        if taken:
            raise AuthError("An account with this email/username already exists. Please sign in.")

        internal_prefix = "STAFF" if clean_role == "Staff" else "STU"
        internal_id = _next_code(conn, "accounts", "account_id", f"{internal_prefix}-USR")

        conn.execute(
            """
            INSERT INTO accounts (
                account_id, email, display_name, role, department,
                password_hash, password_salt, api_key_hash, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                internal_id,
                clean_email,
                clean_name,
                clean_role,
                clean_dept,
                pw_hash,
                pw_salt,
                api_key_hash,
                now,
            ),
        )
        row = conn.execute(
            "SELECT * FROM accounts WHERE account_id = ?", (internal_id,)
        ).fetchone()

    log_audit(
        actor=clean_email,
        action="ACCOUNT_REGISTERED",
        target_id=clean_email,
        details=f"Role={clean_role} | Name={clean_name} | Dept={clean_dept}",
        db_path=db_path,
    )
    return _safe_user(row), raw_api_key


def login_account(
    *,
    username_or_email: str,
    password: str,
    expected_role: str,
    db_path: Path | None = None,
) -> tuple[dict[str, Any], str]:
    """Authenticate user credentials for a specific portal role and issue a fresh API key."""
    clean_email = username_or_email.strip().lower()
    if not clean_email or not password:
        raise AuthError("Please enter both your email/username and password.")

    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM accounts WHERE LOWER(email) = LOWER(?)",
            (clean_email,),
        ).fetchone()
        if row is None:
            raise AuthError(
                f"No account found for '{clean_email}'. Please register first on the {expected_role} Register page."
            )
        if not _verify_password(password, row["password_salt"], row["password_hash"]):
            raise AuthError("Incorrect password. Please check your password and try again.")

        if row["role"] != expected_role:
            other_portal = "Staff Login" if row["role"] == "Staff" else "Student Login"
            raise ForbiddenError(
                f"This account is registered as {row['role']}. Please sign in via the {other_portal} portal."
            )

        raw_api_key, api_key_hash = _generate_unique_api_key()
        conn.execute(
            "UPDATE accounts SET api_key_hash = ? WHERE id = ?",
            (api_key_hash, row["id"]),
        )
        updated = conn.execute("SELECT * FROM accounts WHERE id = ?", (row["id"],)).fetchone()

    log_audit(
        actor=clean_email,
        action="USER_LOGGED_IN",
        target_id=clean_email,
        details=f"Role={expected_role} | Dept={updated['department']}",
        db_path=db_path,
    )
    return _safe_user(updated), raw_api_key


def logout_account(api_key: str, db_path: Path | None = None) -> None:
    """Revoke the active user's API key on sign-out."""
    if not api_key:
        return
    key_hash = _hash_api_key(api_key)
    actor_email = ""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT id, email FROM accounts WHERE api_key_hash = ?",
            (key_hash,),
        ).fetchone()
        if row is not None:
            actor_email = row["email"]
            conn.execute("UPDATE accounts SET api_key_hash = '' WHERE id = ?", (row["id"],))
    if actor_email:
        log_audit(
            actor=actor_email,
            action="USER_LOGGED_OUT",
            target_id=actor_email,
            details="Session API key revoked",
            db_path=db_path,
        )


def _authenticate(
    api_key: str,
    *,
    required_role: str | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Verify the caller's unique API key against SQLite and enforce role access."""
    if not api_key:
        raise ForbiddenError("Authentication required. Please sign in.")
    key_hash = _hash_api_key(api_key)
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM accounts WHERE api_key_hash = ?",
            (key_hash,),
        ).fetchone()
    if row is None:
        raise ForbiddenError("Invalid or expired session. Please sign in again.")
    if required_role and row["role"] != required_role:
        raise ForbiddenError(f"Access denied: {required_role} role required.")
    return dict(row)


def authenticate_session(
    api_key: str,
    *,
    required_role: str | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Public safe wrapper returning the authenticated user's profile."""
    row = _authenticate(api_key, required_role=required_role, db_path=db_path)
    return _safe_user(row)


def _create_escalation_row(
    conn: Any,
    *,
    session_id: str,
    user: dict[str, Any],
    language: str,
    user_query: str,
    reason: str,
    priority: str,
) -> tuple[str, bool]:
    existing = conn.execute(
        """
        SELECT ticket_code
        FROM escalations
        WHERE account_id = ?
          AND status = 'Pending Staff Review'
          AND LOWER(TRIM(user_query)) = LOWER(TRIM(?))
        ORDER BY id DESC
        LIMIT 1
        """,
        (user["account_id"], user_query),
    ).fetchone()
    if existing is not None:
        return str(existing["ticket_code"]), False

    now = now_str()
    ticket_code = _next_code(conn, "escalations", "ticket_code", "ESC-2026")
    conn.execute(
        """
        INSERT INTO escalations (
            ticket_code, session_id, account_id, student_name, student_email, department,
            language, user_query, reason, priority, status, staff_reply, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending Staff Review', '', ?, ?)
        """,
        (
            ticket_code,
            session_id,
            user["account_id"],
            user["display_name"],
            user["email"],
            user["department"],
            language,
            user_query.strip(),
            reason,
            priority,
            now,
            now,
        ),
    )
    return ticket_code, True


def process_student_question(
    *,
    api_key: str,
    session_id: str,
    query_text: str,
    preferred_language: str = "Auto",
    gemini_api_key: str = "",
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Authenticate student, resolve FAQ query, persist conversation, and escalate if needed."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    result: AgentResult = resolve_query(
        query_text,
        preferred_language=preferred_language,
        gemini_api_key=gemini_api_key,
        db_path=db_path,
    )
    is_sensitive_case = result.priority == "Urgent - Sensitive"
    masked_query = mask_pii(query_text)
    pii_was_masked = masked_query != query_text

    ticket_code = ""
    created_ticket = False
    with get_connection(db_path) as conn:
        if result.escalated:
            ticket_code, created_ticket = _create_escalation_row(
                conn,
                session_id=session_id,
                user=user,
                language=result.language,
                user_query=query_text,
                reason=result.escalation_reason,
                priority=result.priority,
            )

        cur = conn.execute(
            """
            INSERT INTO conversations (
                session_id, account_id, student_name, student_email, department,
                language, user_query, bot_answer, source_id, source_title,
                confidence_label, confidence_score, escalated, escalation_reason,
                engine_used, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                user["account_id"],
                user["display_name"],
                user["email"],
                user["department"],
                result.language,
                query_text,
                result.answer,
                result.source_id,
                result.source_title,
                result.confidence_label,
                result.confidence_score,
                1 if result.escalated else 0,
                result.escalation_reason,
                result.engine_used,
                now_str(),
            ),
        )
        conv_id = int(cur.lastrowid)

    log_audit(
        actor=mask_email(user["email"]),
        action="FAQ_QUERY",
        target_id=f"CONV-{conv_id:04d}",
        details=(
            f"Dept={user['department']} | Lang={result.language} | "
            f"Confidence={result.confidence_label} ({result.confidence_score:.2f}) | "
            f"Source={result.source_id or 'None'} | Escalated={result.escalated} | "
            f"PIIMasked={pii_was_masked} | Query={sanitize_for_audit(query_text, is_sensitive=is_sensitive_case)[:120]}"
        ),
        db_path=db_path,
    )
    if ticket_code and created_ticket:
        log_audit(
            actor=mask_email(user["email"]),
            action="SENSITIVE_ESCALATION" if is_sensitive_case else "ESCALATION_CREATED",
            target_id=ticket_code,
            details=f"Priority={result.priority} | Reason={result.escalation_reason}",
            db_path=db_path,
        )

    return {
        "language": result.language,
        "answer": result.answer,
        "source_id": result.source_id,
        "source_title": result.source_title,
        "source_ref": result.source_ref,
        "confidence_label": result.confidence_label,
        "confidence_score": result.confidence_score,
        "escalated": result.escalated,
        "escalation_reason": result.escalation_reason,
        "priority": result.priority,
        "engine_used": result.engine_used,
        "ticket_code": ticket_code,
    }


def escalate_question_to_staff(
    *,
    api_key: str,
    session_id: str,
    language: str,
    query_text: str,
    reason: str = "Student requested direct staff follow-up",
    db_path: Path | None = None,
) -> str:
    """Allow an authenticated student to forward any question directly to Staff Desk."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    with get_connection(db_path) as conn:
        ticket_code, created_ticket = _create_escalation_row(
            conn,
            session_id=session_id,
            user=user,
            language=language,
            user_query=query_text,
            reason=reason,
            priority="Normal",
        )
    if created_ticket:
        log_audit(
            actor=mask_email(user["email"]),
            action="ESCALATION_CREATED",
            target_id=ticket_code,
            details=f"Priority=Normal | Reason={reason}",
            db_path=db_path,
        )
    return ticket_code


def submit_bonafide_request(
    *,
    api_key: str,
    semester: str,
    purpose: str,
    language: str,
    student_name: str | None = None,
    department: str | None = None,
    db_path: Path | None = None,
) -> str:
    """Create a bonafide request tied strictly to the authenticated student (deduplicated)."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    clean_name = (student_name or user["display_name"]).strip()
    clean_dept = (department or user["department"]).strip()
    clean_purpose = purpose.strip()
    if not clean_name or not clean_purpose:
        raise ValueError("Student name and purpose are required.")

    now = now_str()
    with get_connection(db_path) as conn:
        existing = conn.execute(
            """
            SELECT request_code
            FROM bonafide_requests
            WHERE account_id = ?
              AND status = 'Pending'
              AND department = ?
              AND semester = ?
              AND LOWER(TRIM(purpose)) = LOWER(TRIM(?))
            ORDER BY id DESC
            LIMIT 1
            """,
            (user["account_id"], clean_dept, semester, clean_purpose),
        ).fetchone()
        if existing is not None:
            return str(existing["request_code"])

        request_code = _next_code(conn, "bonafide_requests", "request_code", "BON-2026")
        conn.execute(
            """
            INSERT INTO bonafide_requests (
                request_code, account_id, student_name, student_id, student_email,
                department, semester, purpose, language, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
            """,
            (
                request_code,
                user["account_id"],
                clean_name,
                user["email"],
                user["email"],
                clean_dept,
                semester,
                clean_purpose,
                language,
                now,
            ),
        )

    log_audit(
        actor=user["email"],
        action="BONAFIDE_REQUESTED",
        target_id=request_code,
        details=f"Student={clean_name} | Dept={clean_dept} | Purpose={clean_purpose}",
        db_path=db_path,
    )
    return request_code


def get_student_tickets_and_bonafides(
    api_key: str,
    db_path: Path | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Return ONLY the authenticated student's own escalations and bonafide requests."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    with get_connection(db_path) as conn:
        esc_rows = conn.execute(
            """
            SELECT ticket_code, language, user_query, reason, priority, status,
                   staff_reply, created_at, updated_at
            FROM escalations
            WHERE account_id = ?
            ORDER BY id DESC
            """,
            (user["account_id"],),
        ).fetchall()
        bon_rows = conn.execute(
            """
            SELECT request_code, student_name, student_email, department, semester,
                   purpose, language, status, staff_remark, certificate_code,
                   created_at, reviewed_at
            FROM bonafide_requests
            WHERE account_id = ?
            ORDER BY id DESC
            """,
            (user["account_id"],),
        ).fetchall()
    return {
        "escalations": [dict(r) for r in esc_rows],
        "bonafides": [dict(r) for r in bon_rows],
    }


def get_student_resolved_alerts(
    api_key: str,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Return ONLY unread resolved staff replies belonging to the authenticated student."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT ticket_code, user_query, staff_reply, updated_at
            FROM escalations
            WHERE account_id = ?
              AND status = 'Resolved by Staff'
              AND student_seen = 0
            ORDER BY id DESC
            """,
            (user["account_id"],),
        ).fetchall()
    return [dict(r) for r in rows]


def get_student_unread_notifications(
    api_key: str,
    db_path: Path | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Return unread resolved tickets and unread reviewed bonafide decisions for the student."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    with get_connection(db_path) as conn:
        ticket_rows = conn.execute(
            """
            SELECT ticket_code, user_query, staff_reply, updated_at
            FROM escalations
            WHERE account_id = ?
              AND status = 'Resolved by Staff'
              AND student_seen = 0
            ORDER BY id DESC
            """,
            (user["account_id"],),
        ).fetchall()
        bon_rows = conn.execute(
            """
            SELECT request_code, purpose, status, certificate_code, staff_remark, reviewed_at
            FROM bonafide_requests
            WHERE account_id = ?
              AND status IN ('Approved', 'Rejected')
              AND student_seen = 0
            ORDER BY id DESC
            """,
            (user["account_id"],),
        ).fetchall()
    return {
        "tickets": [dict(r) for r in ticket_rows],
        "bonafides": [dict(r) for r in bon_rows],
    }


def mark_student_notifications_seen(
    api_key: str,
    db_path: Path | None = None,
) -> None:
    """Mark all resolved tickets and reviewed bonafide notifications as seen by the student."""
    user = _authenticate(api_key, required_role="Student", db_path=db_path)
    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE escalations
            SET student_seen = 1
            WHERE account_id = ?
              AND status IN ('Resolved by Staff', 'Cleared by Staff')
              AND student_seen = 0
            """,
            (user["account_id"],),
        )
        conn.execute(
            """
            UPDATE bonafide_requests
            SET student_seen = 1
            WHERE account_id = ?
              AND status IN ('Approved', 'Rejected')
              AND student_seen = 0
            """,
            (user["account_id"],),
        )


def get_approved_faqs(db_path: Path | None = None) -> list[dict[str, Any]]:
    """Return approved FAQs from SQLite knowledge base."""
    return load_faqs(db_path=db_path)


def get_staff_overview(
    api_key: str,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Return all student escalations, bonafide requests, and chat count for Staff Desk."""
    _authenticate(api_key, required_role="Staff", db_path=db_path)
    with get_connection(db_path) as conn:
        esc_rows = conn.execute(
            """
            SELECT ticket_code, student_name, student_email, department, priority,
                   language, user_query, reason, status, staff_reply, reviewed_by,
                   created_at, updated_at
            FROM escalations
            ORDER BY id DESC
            """
        ).fetchall()
        bon_rows = conn.execute(
            """
            SELECT request_code, student_name, student_email, department, semester,
                   purpose, language, status, staff_remark, certificate_code,
                   reviewed_by, created_at, reviewed_at
            FROM bonafide_requests
            ORDER BY id DESC
            """
        ).fetchall()
        conv_count = int(conn.execute("SELECT COUNT(*) FROM conversations").fetchone()[0])
    return {
        "escalations": [dict(r) for r in esc_rows],
        "bonafides": [dict(r) for r in bon_rows],
        "conversation_count": conv_count,
    }


def resolve_escalation_as_staff(
    *,
    api_key: str,
    ticket_code: str,
    staff_reply: str,
    status: str = "Resolved by Staff",
    smtp_config: dict[str, str] | None = None,
    db_path: Path | None = None,
) -> None:
    """Resolve a student escalation ticket, mark unread for student, and send email notification."""
    staff = _authenticate(api_key, required_role="Staff", db_path=db_path)
    clean_reply = staff_reply.strip()
    if not clean_reply:
        raise ValueError("Please enter a staff reply.")
    reviewer = f"{staff['display_name']} ({staff['email']})"

    student_email = ""
    student_name = ""
    user_query = ""
    with get_connection(db_path) as conn:
        esc = conn.execute(
            "SELECT student_email, student_name, user_query FROM escalations WHERE ticket_code = ?",
            (ticket_code,),
        ).fetchone()
        if esc is not None:
            student_email = esc["student_email"] or ""
            student_name = esc["student_name"] or ""
            user_query = esc["user_query"] or ""
        conn.execute(
            """
            UPDATE escalations
            SET status = ?, staff_reply = ?, reviewed_by = ?, student_seen = 0, updated_at = ?
            WHERE ticket_code = ?
            """,
            (status, clean_reply, reviewer, now_str(), ticket_code),
        )

    log_audit(
        actor=staff["email"],
        action="ESCALATION_UPDATED",
        target_id=ticket_code,
        details=f"Staff={reviewer} | Status={status} | Reply={mask_pii(clean_reply)[:80]}",
        db_path=db_path,
    )

    if student_email:
        send_email_notification(
            recipient_email=student_email,
            recipient_name=student_name,
            event_type="TICKET_RESOLVED",
            target_code=ticket_code,
            subject=f"[College Helpdesk] Staff replied to your ticket {ticket_code}",
            body=(
                f"Dear {student_name or 'Student'},\n\n"
                f"College Staff ({staff['display_name']}) has responded to your helpdesk inquiry ({ticket_code}).\n\n"
                f"Your Question: {user_query}\n"
                f"Staff Reply: {clean_reply}\n\n"
                "Please sign in to the Student Helpdesk portal (My Tickets & Replies) to view full details.\n"
            ),
            smtp_config=smtp_config,
            db_path=db_path,
        )


def clear_escalation_as_staff(
    *,
    api_key: str,
    ticket_code: str,
    db_path: Path | None = None,
) -> None:
    """Clear a pending escalation from Staff Desk while keeping it in database history."""
    staff = _authenticate(api_key, required_role="Staff", db_path=db_path)
    reviewer = f"{staff['display_name']} ({staff['email']})"

    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE escalations
            SET status = 'Cleared by Staff', reviewed_by = ?, student_seen = 1, updated_at = ?
            WHERE ticket_code = ?
            """,
            (reviewer, now_str(), ticket_code),
        )

    log_audit(
        actor=staff["email"],
        action="ESCALATION_CLEARED",
        target_id=ticket_code,
        details=f"Staff={reviewer} | Removed from active Staff Desk; retained in database history",
        db_path=db_path,
    )


def review_bonafide_as_staff(
    *,
    api_key: str,
    request_code: str,
    decision: str,
    staff_remark: str,
    smtp_config: dict[str, str] | None = None,
    db_path: Path | None = None,
) -> str:
    """Approve or reject a bonafide request, notify student via email, and return certificate code."""
    staff = _authenticate(api_key, required_role="Staff", db_path=db_path)
    cert_code = f"CERT-{request_code}" if decision == "Approved" else ""
    reviewer = f"{staff['display_name']} ({staff['email']})"

    student_email = ""
    student_name = ""
    purpose = ""
    with get_connection(db_path) as conn:
        bon = conn.execute(
            "SELECT student_email, student_name, purpose FROM bonafide_requests WHERE request_code = ?",
            (request_code,),
        ).fetchone()
        if bon is not None:
            student_email = bon["student_email"] or ""
            student_name = bon["student_name"] or ""
            purpose = bon["purpose"] or ""
        conn.execute(
            """
            UPDATE bonafide_requests
            SET status = ?, staff_remark = ?, certificate_code = ?, reviewed_by = ?, student_seen = 0, reviewed_at = ?
            WHERE request_code = ?
            """,
            (decision, staff_remark.strip(), cert_code, reviewer, now_str(), request_code),
        )

    log_audit(
        actor=staff["email"],
        action=f"BONAFIDE_{decision.upper()}",
        target_id=request_code,
        details=f"Staff={reviewer} | CertCode={cert_code or 'None'} | Remark={mask_pii(staff_remark.strip())}",
        db_path=db_path,
    )

    if student_email:
        cert_line = f"Certificate Code: {cert_code}\n" if cert_code else ""
        send_email_notification(
            recipient_email=student_email,
            recipient_name=student_name,
            event_type=f"BONAFIDE_{decision.upper()}",
            target_code=request_code,
            subject=f"[College Helpdesk] Bonafide Request {request_code} — {decision}",
            body=(
                f"Dear {student_name or 'Student'},\n\n"
                f"Your Bonafide Certificate request ({request_code} — {purpose}) has been {decision.upper()} by {staff['display_name']}.\n"
                f"{cert_line}"
                f"Staff Remark: {staff_remark.strip() or decision}\n\n"
                "Please sign in to the Student Helpdesk portal (Bonafide Request) to view or download your certificate.\n"
            ),
            smtp_config=smtp_config,
            db_path=db_path,
        )
    return cert_code


def get_staff_history_and_audit(
    api_key: str,
    db_path: Path | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Return PII-masked conversation logs, escalation history, email log, and audit trail."""
    _authenticate(api_key, required_role="Staff", db_path=db_path)
    with get_connection(db_path) as conn:
        conv_rows = conn.execute(
            """
            SELECT id, student_name, student_email, department, language, user_query,
                   bot_answer, source_id, confidence_label, confidence_score,
                   escalated, escalation_reason, engine_used, created_at
            FROM conversations
            ORDER BY id DESC
            """
        ).fetchall()
        esc_rows = conn.execute(
            """
            SELECT ticket_code, student_name, student_email, department, priority,
                   language, user_query, reason, status, staff_reply, reviewed_by,
                   created_at, updated_at
            FROM escalations
            ORDER BY id DESC
            """
        ).fetchall()
        email_rows = conn.execute(
            """
            SELECT id, recipient_email, recipient_name, event_type, target_code,
                   subject, delivery_status, created_at
            FROM email_notifications
            ORDER BY id DESC
            """
        ).fetchall()
        audit_rows = conn.execute(
            """
            SELECT id, actor, action, target_id, details, created_at
            FROM audit_logs
            ORDER BY id DESC
            """
        ).fetchall()

    masked_convs: list[dict[str, Any]] = []
    for r in conv_rows:
        item = dict(r)
        is_sens = "Sensitive" in (item.get("escalation_reason") or "")
        item["student_email"] = mask_email(item.get("student_email") or "")
        item["user_query"] = sanitize_for_audit(item.get("user_query") or "", is_sensitive=is_sens)
        item["bot_answer"] = mask_pii(item.get("bot_answer") or "")
        masked_convs.append(item)

    masked_escs: list[dict[str, Any]] = []
    for r in esc_rows:
        item = dict(r)
        is_sens = item.get("priority") == "Urgent - Sensitive"
        item["student_email"] = mask_email(item.get("student_email") or "")
        item["user_query"] = sanitize_for_audit(item.get("user_query") or "", is_sensitive=is_sens)
        item["staff_reply"] = mask_pii(item.get("staff_reply") or "")
        masked_escs.append(item)

    masked_emails: list[dict[str, Any]] = []
    for r in email_rows:
        item = dict(r)
        item["recipient_email"] = mask_email(item.get("recipient_email") or "")
        masked_emails.append(item)

    return {
        "conversations": masked_convs,
        "escalations": masked_escs,
        "email_notifications": masked_emails,
        "audit_logs": [dict(r) for r in audit_rows],
    }
