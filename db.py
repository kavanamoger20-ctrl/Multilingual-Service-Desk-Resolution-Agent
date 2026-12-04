"""SQLite database schema, safe migrations, and FAQ knowledge-base syncing."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

DB_PATH = Path(__file__).parent / "helpdesk.db"
FAQS_JSON_PATH = Path(__file__).parent / "faqs.json"


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _resolve_db_path(db_path: Path | None) -> Path:
    return db_path if db_path is not None else DB_PATH


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(_resolve_db_path(db_path)), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, col_def: str) -> None:
    cols = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_def}")


def sync_approved_faqs(
    db_path: Path | None = None,
    faqs_path: Path = FAQS_JSON_PATH,
) -> None:
    """Seed or update the SQLite approved_faqs table from faqs.json."""
    if not faqs_path.exists():
        return
    with open(faqs_path, "r", encoding="utf-8") as f:
        faqs = json.load(f)

    now = now_str()
    with get_connection(db_path) as conn:
        for faq in faqs:
            conn.execute(
                """
                INSERT INTO approved_faqs (
                    faq_id, category, title_en, title_kn,
                    keywords_en, keywords_kn, keywords_kanglish,
                    answer_en, answer_kn, answer_kanglish, source, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(faq_id) DO UPDATE SET
                    category = excluded.category,
                    title_en = excluded.title_en,
                    title_kn = excluded.title_kn,
                    keywords_en = excluded.keywords_en,
                    keywords_kn = excluded.keywords_kn,
                    keywords_kanglish = excluded.keywords_kanglish,
                    answer_en = excluded.answer_en,
                    answer_kn = excluded.answer_kn,
                    answer_kanglish = excluded.answer_kanglish,
                    source = excluded.source,
                    updated_at = excluded.updated_at
                """,
                (
                    faq["id"],
                    faq.get("category", ""),
                    faq.get("title_en", ""),
                    faq.get("title_kn", ""),
                    json.dumps(faq.get("keywords_en", []), ensure_ascii=False),
                    json.dumps(faq.get("keywords_kn", []), ensure_ascii=False),
                    json.dumps(faq.get("keywords_kanglish", []), ensure_ascii=False),
                    faq.get("answer_en", ""),
                    faq.get("answer_kn", ""),
                    faq.get("answer_kanglish", ""),
                    faq.get("source", ""),
                    now,
                ),
            )


def load_approved_faqs_from_db(db_path: Path | None = None) -> list[dict[str, Any]]:
    """Load approved college FAQs directly from SQLite (single source of truth)."""
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM approved_faqs ORDER BY faq_id ASC").fetchall()
    result: list[dict[str, Any]] = []
    for r in rows:
        result.append(
            {
                "id": r["faq_id"],
                "category": r["category"],
                "title_en": r["title_en"],
                "title_kn": r["title_kn"],
                "keywords_en": json.loads(r["keywords_en"] or "[]"),
                "keywords_kn": json.loads(r["keywords_kn"] or "[]"),
                "keywords_kanglish": json.loads(r["keywords_kanglish"] or "[]"),
                "answer_en": r["answer_en"],
                "answer_kn": r["answer_kn"],
                "answer_kanglish": r["answer_kanglish"],
                "source": r["source"],
            }
        )
    return result


def init_db(db_path: Path | None = None) -> None:
    """Create tables if they do not exist, migrate missing columns, and sync FAQs."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT UNIQUE NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                display_name TEXT NOT NULL,
                role TEXT NOT NULL,
                department TEXT NOT NULL DEFAULT 'General',
                password_hash TEXT NOT NULL DEFAULT '',
                password_salt TEXT NOT NULL DEFAULT '',
                api_key_hash TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS approved_faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                faq_id TEXT UNIQUE NOT NULL,
                category TEXT NOT NULL,
                title_en TEXT NOT NULL,
                title_kn TEXT NOT NULL,
                keywords_en TEXT NOT NULL DEFAULT '[]',
                keywords_kn TEXT NOT NULL DEFAULT '[]',
                keywords_kanglish TEXT NOT NULL DEFAULT '[]',
                answer_en TEXT NOT NULL,
                answer_kn TEXT NOT NULL,
                answer_kanglish TEXT NOT NULL DEFAULT '',
                source TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                account_id TEXT NOT NULL DEFAULT '',
                student_name TEXT NOT NULL DEFAULT '',
                student_email TEXT NOT NULL DEFAULT '',
                department TEXT NOT NULL DEFAULT '',
                language TEXT NOT NULL,
                user_query TEXT NOT NULL,
                bot_answer TEXT NOT NULL,
                source_id TEXT,
                source_title TEXT,
                confidence_label TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                escalated INTEGER NOT NULL DEFAULT 0,
                escalation_reason TEXT,
                engine_used TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS escalations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_code TEXT UNIQUE NOT NULL,
                session_id TEXT NOT NULL,
                account_id TEXT NOT NULL DEFAULT '',
                student_name TEXT NOT NULL DEFAULT '',
                student_email TEXT NOT NULL DEFAULT '',
                department TEXT NOT NULL DEFAULT '',
                language TEXT NOT NULL,
                user_query TEXT NOT NULL,
                reason TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending Staff Review',
                staff_reply TEXT DEFAULT '',
                reviewed_by TEXT NOT NULL DEFAULT '',
                student_seen INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS bonafide_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_code TEXT UNIQUE NOT NULL,
                account_id TEXT NOT NULL DEFAULT '',
                student_name TEXT NOT NULL,
                student_id TEXT NOT NULL,
                student_email TEXT NOT NULL DEFAULT '',
                department TEXT NOT NULL,
                semester TEXT NOT NULL,
                purpose TEXT NOT NULL,
                language TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                staff_remark TEXT DEFAULT '',
                certificate_code TEXT DEFAULT '',
                reviewed_by TEXT NOT NULL DEFAULT '',
                student_seen INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                reviewed_at TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS email_notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipient_email TEXT NOT NULL,
                recipient_name TEXT NOT NULL DEFAULT '',
                event_type TEXT NOT NULL,
                target_code TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                delivery_status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                target_id TEXT DEFAULT '',
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        _ensure_column(conn, "accounts", "email", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "accounts", "password_hash", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "accounts", "password_salt", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "accounts", "api_key_hash", "TEXT NOT NULL DEFAULT ''")

        _ensure_column(conn, "approved_faqs", "keywords_kanglish", "TEXT NOT NULL DEFAULT '[]'")
        _ensure_column(conn, "approved_faqs", "answer_kanglish", "TEXT NOT NULL DEFAULT ''")

        _ensure_column(conn, "conversations", "account_id", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "conversations", "student_name", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "conversations", "student_email", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "conversations", "department", "TEXT NOT NULL DEFAULT ''")

        _ensure_column(conn, "escalations", "account_id", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "escalations", "student_name", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "escalations", "student_email", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "escalations", "department", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "escalations", "reviewed_by", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "escalations", "student_seen", "INTEGER NOT NULL DEFAULT 1")

        _ensure_column(conn, "bonafide_requests", "account_id", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "bonafide_requests", "student_email", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "bonafide_requests", "reviewed_by", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "bonafide_requests", "student_seen", "INTEGER NOT NULL DEFAULT 1")

        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_accounts_email_unique
            ON accounts (LOWER(email))
            WHERE email != ''
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_accounts_apikey_unique
            ON accounts (api_key_hash)
            WHERE api_key_hash != ''
            """
        )

    sync_approved_faqs(db_path=db_path)


def log_audit(
    actor: str,
    action: str,
    details: str,
    target_id: str = "",
    db_path: Path | None = None,
) -> None:
    """Append an entry to the immutable audit trail."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO audit_logs (actor, action, target_id, details, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (actor, action, target_id, details, now_str()),
        )
