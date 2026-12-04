"""Email notification service: sends SMTP emails when configured and logs to SQLite."""

from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from db import get_connection, log_audit, now_str
from privacy import mask_email


def _resolve_smtp_config(smtp_config: dict[str, str] | None = None) -> dict[str, str]:
    cfg = smtp_config or {}
    return {
        "host": (cfg.get("host") or os.getenv("SMTP_HOST", "smtp.gmail.com")).strip(),
        "port": (cfg.get("port") or os.getenv("SMTP_PORT", "587")).strip(),
        "user": (cfg.get("user") or os.getenv("SMTP_USER", "")).strip(),
        "password": (cfg.get("password") or os.getenv("SMTP_PASSWORD", "")).strip(),
        "sender": (cfg.get("sender") or os.getenv("SMTP_FROM", "") or cfg.get("user") or os.getenv("SMTP_USER", "")).strip(),
    }


def send_email_notification(
    *,
    recipient_email: str,
    recipient_name: str,
    event_type: str,
    target_code: str,
    subject: str,
    body: str,
    smtp_config: dict[str, str] | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Send an email notification if SMTP is configured and always log in SQLite."""
    clean_email = recipient_email.strip()
    if not clean_email or "@" not in clean_email:
        status = "Skipped (no email address)"
    else:
        cfg = _resolve_smtp_config(smtp_config)
        if cfg["host"] and cfg["user"] and cfg["password"]:
            try:
                msg = EmailMessage()
                msg["Subject"] = subject
                msg["From"] = cfg["sender"] or cfg["user"]
                msg["To"] = clean_email
                msg.set_content(body)

                port = int(cfg["port"] or 587)
                if port == 465:
                    with smtplib.SMTP_SSL(cfg["host"], port, timeout=10) as server:
                        server.login(cfg["user"], cfg["password"])
                        server.send_message(msg)
                else:
                    with smtplib.SMTP(cfg["host"], port, timeout=10) as server:
                        server.ehlo()
                        server.starttls()
                        server.login(cfg["user"], cfg["password"])
                        server.send_message(msg)
                status = "Sent via SMTP"
            except Exception as exc:
                status = f"Queued (SMTP error: {type(exc).__name__})"
        else:
            status = "Logged (configure SMTP to deliver live email)"

    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO email_notifications (
                recipient_email, recipient_name, event_type, target_code,
                subject, body, delivery_status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                clean_email,
                recipient_name.strip(),
                event_type,
                target_code,
                subject,
                body,
                status,
                now_str(),
            ),
        )

    log_audit(
        actor="System Notifier",
        action="EMAIL_NOTIFICATION",
        target_id=target_code,
        details=f"To={mask_email(clean_email)} | Event={event_type} | Status={status}",
        db_path=db_path,
    )
    return {
        "recipient_email": clean_email,
        "subject": subject,
        "delivery_status": status,
    }
