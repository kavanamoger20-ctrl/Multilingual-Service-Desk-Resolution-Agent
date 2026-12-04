"""Personal data protection and PII masking helpers for audit and general displays."""

from __future__ import annotations

import re

# Match 10-digit Indian/international phone numbers with optional +91 / separators
_PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?(?:\d[\s-]?){10,12}\b")
_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-])([A-Za-z0-9._%+-]*)(@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
# Match common university roll/USN patterns like 4AL22CS045 or 1AB22EC012 or explicit roll/id numbers
_USN_RE = re.compile(r"\b\d[A-Za-z]{2}\d{2}[A-Za-z]{2,4}\d{2,4}\b", re.IGNORECASE)
_ROLL_HINT_RE = re.compile(
    r"\b(?:roll\s*(?:no|number|#)?|usn|reg(?:istration)?\s*(?:no|number)?|aadhaar|aadhar)\s*[:#-]?\s*[A-Za-z0-9-]{4,16}\b",
    re.IGNORECASE,
)


def mask_email(email: str) -> str:
    """Mask an email address for general/audit displays (e.g., k***@alvas.edu)."""
    cleaned = email.strip()
    if "@" not in cleaned:
        return "***" if cleaned else ""
    local, domain = cleaned.split("@", 1)
    prefix = local[0] if local else "*"
    return f"{prefix}***@{domain}"


def mask_pii(text: str) -> str:
    """Mask phone numbers, email addresses, and roll/USN/ID numbers in free text."""
    if not text:
        return ""
    masked = _EMAIL_RE.sub(lambda m: f"{m.group(1)}***{m.group(3)}", text)
    masked = _ROLL_HINT_RE.sub("[ID/ROLL MASKED]", masked)
    masked = _USN_RE.sub("[USN MASKED]", masked)
    masked = _PHONE_RE.sub("[PHONE MASKED]", masked)
    return masked


def sanitize_for_audit(text: str, *, is_sensitive: bool = False) -> str:
    """Mask PII and redact sensitive complaint details for general/audit displays."""
    if is_sensitive:
        return "[SENSITIVE COMPLAINT REDACTED — RESTRICTED TO STAFF DESK]"
    return mask_pii(text)
