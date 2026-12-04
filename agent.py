"""Multilingual College Helpdesk Resolution Agent (English, Kannada & Kanglish).

Rules enforced by design:
1. Answers ONLY from approved FAQs stored in SQLite (never invents policies).
2. Detects sensitive/urgent cases (ragging, harassment, medical/mental health
   emergencies, fee disputes) BEFORE FAQ matching and routes straight to staff.
3. Detects English, Kannada script, and Romanized Kannada/English ('Kanglish').
4. Supports Gemini (`google-genai` SDK + REST fallback) grounded strictly in
   approved FAQs, plus a zero-key local fallback matcher.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import requests

from db import load_approved_faqs_from_db

FAQS_PATH = Path(__file__).parent / "faqs.json"

SENSITIVE_KEYWORDS_EN = [
    "ragging",
    "harass",
    "harassment",
    "bully",
    "bullying",
    "abuse",
    "assault",
    "threat",
    "blackmail",
    "suicide",
    "self harm",
    "self-harm",
    "depression",
    "mental health",
    "panic attack",
    "medical emergency",
    "health emergency",
    "fainted",
    "bleeding",
    "hospital",
    "emergency",
    "ambulance",
    "police",
    "fraud",
    "bribe",
    "scam",
    "theft",
    "stolen",
    "complaint",
    "grievance",
    "unsafe",
    "fee dispute",
    "dispute",
    "overcharged",
    "double charged",
    "double payment",
    "refund issue",
    "wrongly charged",
]

SENSITIVE_KEYWORDS_KN = [
    "ರ್ಯಾಗಿಂಗ್",
    "ಕಿರುಕುಳ",
    "ಬೆದರಿಕೆ",
    "ತುರ್ತು",
    "ವೈದ್ಯಕೀಯ ತುರ್ತು",
    "ಆಸ್ಪತ್ರೆ",
    "ಪೊಲೀಸ್",
    "ಮೋಸ",
    "ಲಂಚ",
    "ದೂರು",
    "ಅಪಾಯ",
    "ಆರೋಗ್ಯ ತುರ್ತು",
    "ಶುಲ್ಕ ವಿವಾದ",
    "ಹೆಚ್ಚುವರಿ ಶುಲ್ಕ",
]

SENSITIVE_KEYWORDS_KANGLISH = [
    "ragging agtide",
    "kirukula",
    "bedarike",
    "thurtu",
    "dourjanya",
    "mosavagide",
    "health emergency",
    "fee dispute",
    "double charge",
]

# Romanized Kannada markers to distinguish Kanglish from standard English
KANGLISH_MARKERS = {
    "yavaga", "hege", "hegide", "eshtu", "elli", "yake", "enu", "yaaru",
    "beku", "illa", "ide", "ideya", "sigutte", "sigutta", "aagutte", "aagutta",
    "madodu", "madbeku", "madbohudu", "madtare", "kodtare", "kodi", "heli",
    "helri", "nodri", "tanni", "pustaka", "parikshe", "shulka", "vidyarthi",
    "pramanapatra", "nimma", "nanna", "nanage", "mattu", "athava", "olage",
    "tanka", "varege", "bandre", "hogbeku", "kattodu", "kaleduhogide",
    "dayavittu", "namaskara", "kelsa", "dina", "samaya", "agtide",
}

SYNONYM_MAP = {
    "hours": "timing",
    "timings": "timing",
    "time": "timing",
    "open": "timing",
    "close": "timing",
    "books": "book",
    "borrow": "book",
    "lend": "book",
    "issue": "issued",
    "admit": "hall",
    "card": "ticket",
    "recheck": "revaluation",
    "rechecking": "revaluation",
    "arrear": "backlog",
    "supplementary": "backlog",
    "wi-fi": "wifi",
    "internet": "wifi",
    "counseling": "counselor",
    "counselling": "counselor",
    "certificate": "bonafide",
    "study": "bonafide",
}


@dataclass
class AgentResult:
    language: str
    answer: str
    source_id: str
    source_title: str
    source_ref: str
    confidence_label: str  # "High" or "Low"
    confidence_score: float
    escalated: bool
    escalation_reason: str
    priority: str
    engine_used: str


def load_faqs(
    path: Path = FAQS_PATH,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Load approved FAQs from SQLite first, falling back to faqs.json if empty."""
    try:
        db_faqs = load_approved_faqs_from_db(db_path=db_path)
        if db_faqs:
            return db_faqs
    except Exception:
        pass
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_language(text: str, preferred: str = "Auto") -> str:
    """Return 'Kannada', 'Kanglish', or 'English'."""
    if preferred in ("English", "Kannada", "Kanglish"):
        return preferred
    # Kannada Unicode block: U+0C80 to U+0CFF
    if any("\u0c80" <= ch <= "\u0cff" for ch in text):
        return "Kannada"
    words = set(re.findall(r"[a-z]+", text.lower()))
    if words & KANGLISH_MARKERS:
        return "Kanglish"
    return "English"


def is_sensitive_query(text: str) -> tuple[bool, str]:
    lowered = text.lower()
    for kw in SENSITIVE_KEYWORDS_EN:
        if kw in lowered:
            return True, f"Sensitive/urgent keyword detected: '{kw}'"
    for kw in SENSITIVE_KEYWORDS_KANGLISH:
        if kw in lowered:
            return True, f"Sensitive Kanglish keyword detected: '{kw}'"
    for kw in SENSITIVE_KEYWORDS_KN:
        if kw in text:
            return True, f"Sensitive Kannada keyword detected: '{kw}'"
    return False, ""


STOP_WORDS_EN = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "get", "how", "i", "in", "is", "it", "me", "my", "of",
    "on", "or", "please", "tell", "the", "to", "what", "when", "where",
    "which", "who", "will", "with",
}

STOP_WORDS_KN = {
    "ಏನು", "ಯಾವಾಗ", "ಎಲ್ಲಿ", "ಹೇಗೆ", "ಯಾರು", "ಎಷ್ಟು",
    "ಸಿಗುತ್ತದೆ", "ಬೇಕು", "ಇದೆ", "ಇದೆಯೇ", "ತಿಳಿಸಿ", "ಮಾಡಬೇಕು", "ಪಡೆಯುವುದು",
}

STOP_WORDS_KANGLISH = {
    "yavaga", "hege", "eshtu", "elli", "enu", "beku", "mattu", "nalli",
    "ge", "inda", "na", "madodu", "madbeku", "madbohudu", "sigutte",
}


def _tokenize(text: str) -> set[str]:
    normalized = text.lower().replace("wi-fi", "wifi")
    cleaned = re.sub(r"[^\w\u0c80-\u0cff\s]", " ", normalized)
    tokens: set[str] = set()
    for tok in cleaned.split():
        if (
            len(tok) >= 2
            and tok not in STOP_WORDS_EN
            and tok not in STOP_WORDS_KN
            and tok not in STOP_WORDS_KANGLISH
        ):
            tokens.add(SYNONYM_MAP.get(tok, tok))
    return tokens


def _score_faq(query: str, faq: dict[str, Any]) -> float:
    q_lower = query.lower().strip().replace("wi-fi", "wifi")
    q_tokens = _tokenize(query)
    if not q_tokens:
        return 0.0

    keywords = (
        [k.lower().replace("wi-fi", "wifi") for k in faq.get("keywords_en", [])]
        + faq.get("keywords_kn", [])
        + [k.lower().replace("wi-fi", "wifi") for k in faq.get("keywords_kanglish", [])]
    )
    matched_exact_phrases: set[str] = set()
    matched_tokens: set[str] = set()

    for kw in keywords:
        if kw in q_lower or kw in query:
            matched_exact_phrases.add(kw)
            matched_tokens |= _tokenize(kw) & q_tokens
        else:
            kw_tokens = _tokenize(kw)
            matched_tokens |= kw_tokens & q_tokens

    faq_text = (
        f"{faq.get('title_en', '')} {faq.get('title_kn', '')} "
        f"{faq.get('category', '')} {faq.get('answer_en', '')} "
        f"{faq.get('answer_kn', '')} {faq.get('answer_kanglish', '')}"
    )
    faq_tokens = _tokenize(faq_text) | _tokenize(" ".join(keywords))
    query_coverage = len(q_tokens & faq_tokens) / max(len(q_tokens), 1)

    seq_en = SequenceMatcher(None, q_lower, faq.get("title_en", "").lower()).ratio()
    seq_kn = SequenceMatcher(None, query, faq.get("title_kn", "")).ratio()
    seq_best = max(seq_en, seq_kn)

    # Deduplicate phrase hits by unique token footprint so synonyms don't double-count
    unique_phrase_hits = min(len(matched_exact_phrases), max(len(matched_tokens), 1))
    raw = (
        min(unique_phrase_hits * 0.36, 0.62)
        + min(len(matched_tokens) * 0.14, 0.24)
        + query_coverage * 0.35
        + seq_best * 0.20
    )
    # Guard against out-of-scope multi-word queries matching only a single stray keyword
    if len(q_tokens) >= 4 and query_coverage < 0.25:
        raw = min(raw, 0.50)
    return round(min(raw, 0.98), 2)


def _match_with_local(query: str, faqs: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, float]:
    best_faq = None
    best_score = 0.0
    for faq in faqs:
        score = _score_faq(query, faq)
        if score > best_score:
            best_score = score
            best_faq = faq
    if best_score < 0.58:
        return None, best_score
    return best_faq, best_score


def _parse_gemini_json(
    raw_text: str,
    faqs: list[dict[str, Any]],
    engine_label: str,
) -> tuple[dict[str, Any] | None, float, str, str | None]:
    parsed = json.loads(raw_text)
    faq_id = parsed.get("faq_id")
    conf = str(parsed.get("confidence", "Low"))
    score = float(parsed.get("score", 0.0))
    custom_reply = parsed.get("reply")
    faq_map = {f["id"]: f for f in faqs}
    if faq_id in faq_map and conf == "High":
        reply_text = str(custom_reply).strip() if custom_reply else None
        return faq_map[faq_id], max(min(score, 0.99), 0.75), engine_label, reply_text
    return None, min(score, 0.35), engine_label, None


def _match_with_gemini(
    query: str,
    lang: str,
    faqs: list[dict[str, Any]],
    api_key: str,
) -> tuple[dict[str, Any] | None, float, str, str | None] | None:
    """Use Gemini (`google-genai` SDK first, REST fallback) strictly grounded in approved FAQs."""
    faq_summary = [
        {
            "id": f["id"],
            "category": f["category"],
            "title_en": f["title_en"],
            "title_kn": f["title_kn"],
            "answer_en": f["answer_en"],
            "answer_kn": f["answer_kn"],
            "answer_kanglish": f.get("answer_kanglish", ""),
        }
        for f in faqs
    ]

    prompt = (
        "You are a strict college helpdesk router.\n"
        "Pick the ONE approved FAQ ID that directly answers the student question.\n"
        f"Target reply language: {lang}.\n"
        "If NO approved FAQ clearly answers the question (for example hostel fee amount when only hostel gate timings/tuition fees exist), "
        "return faq_id as null, confidence as 'Low', and reply as null.\n"
        "Never invent facts outside the FAQ list. Keep official terms (e.g., Bonafide Certificate, Exam Cell, Block A) accurate.\n"
        "Reply ONLY with valid JSON: "
        '{"faq_id": "FAQ-01" or null, "confidence": "High" or "Low", "score": 0.0 to 1.0, "reply": "..." or null}\n\n'
        f"Approved FAQs:\n{json.dumps(faq_summary, ensure_ascii=False)}\n\n"
        f"Student Question: {query}"
    )

    # 1. Try google-genai SDK if installed
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key.strip())
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                response_mime_type="application/json",
            ),
        )
        if response and response.text:
            return _parse_gemini_json(response.text, faqs, "Gemini API (google-genai)")
    except ImportError:
        pass
    except Exception:
        return None

    # 2. Fallback to Gemini REST API via requests
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={api_key.strip()}"
    )
    try:
        resp = requests.post(
            url,
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
            },
            timeout=12,
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
        return _parse_gemini_json(raw_text, faqs, "Gemini API (FAQ-Grounded)")
    except Exception:
        return None


def resolve_query(
    query: str,
    preferred_language: str = "Auto",
    gemini_api_key: str = "",
    db_path: Path | None = None,
) -> AgentResult:
    """Resolve a student query strictly from approved SQLite FAQs or escalate to staff."""
    faqs = load_faqs(db_path=db_path)
    lang = detect_language(query, preferred_language)
    clean_query = query.strip()

    # 1. Safety / Sensitive case check (always escalates before FAQ matching)
    sensitive, reason = is_sensitive_query(clean_query)
    if sensitive:
        if lang == "Kannada":
            msg = (
                "ನಿಮ್ಮ ಪ್ರಶ್ನೆಯು ಸೂಕ್ಷ್ಮ ಅಥವಾ ತುರ್ತು ವಿಷಯವನ್ನು ಒಳಗೊಂಡಿದೆ. ನಾನು ಇದನ್ನು ನೇರವಾಗಿ ಕಾಲೇಜು ಸಿಬ್ಬಂದಿಗೆ ಕಳುಹಿಸಿದ್ದೇನೆ. "
                "ದಯವಿಟ್ಟು ತಕ್ಷಣ ಕ್ಯಾಂಪಸ್ ಸಹಾಯವಾಣಿ ಅಥವಾ ವಿದ್ಯಾರ್ಥಿ ಕಲ್ಯಾಣ ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ."
            )
        elif lang == "Kanglish":
            msg = (
                "Nimma prashne sensitive athava urgent vishaya hididide. Naanu idanna neravagi College Staff ge priority review ge kalisiddene. "
                "Dayavittu takshana Student Welfare Desk athava campus helpline contact madi."
            )
        else:
            msg = (
                "Your message mentions a sensitive or urgent issue. I have escalated this straight to college staff for priority review. "
                "Please also contact the College Student Welfare Desk immediately."
            )
        return AgentResult(
            language=lang,
            answer=msg,
            source_id="",
            source_title="",
            source_ref="",
            confidence_label="Low",
            confidence_score=0.0,
            escalated=True,
            escalation_reason=reason,
            priority="Urgent - Sensitive",
            engine_used="Safety Policy Guard",
        )

    # 2. Try optional Gemini API if key is provided; fall back safely to local matcher
    key = gemini_api_key.strip() or os.getenv("GEMINI_API_KEY", "").strip()
    matched_faq: dict[str, Any] | None = None
    score = 0.0
    engine = "Local Multilingual FAQ Matcher"
    gemini_reply: str | None = None

    if key:
        gem = _match_with_gemini(clean_query, lang, faqs, key)
        if gem is not None:
            matched_faq, score, engine, gemini_reply = gem
        else:
            matched_faq, score = _match_with_local(clean_query, faqs)
            engine = "Local Multilingual FAQ Matcher (Gemini Fallback)"
    else:
        matched_faq, score = _match_with_local(clean_query, faqs)

    # 3. High-confidence approved FAQ answer
    if matched_faq is not None:
        if lang == "Kannada":
            default_answer = matched_faq["answer_kn"]
            title = matched_faq["title_kn"]
        elif lang == "Kanglish":
            default_answer = matched_faq.get("answer_kanglish") or matched_faq["answer_en"]
            title = matched_faq["title_en"]
        else:
            default_answer = matched_faq["answer_en"]
            title = matched_faq["title_en"]

        answer = gemini_reply or default_answer
        return AgentResult(
            language=lang,
            answer=answer,
            source_id=matched_faq["id"],
            source_title=title,
            source_ref=matched_faq["source"],
            confidence_label="High",
            confidence_score=score,
            escalated=False,
            escalation_reason="",
            priority="Normal",
            engine_used=engine,
        )

    # 4. Zero-hallucination rule: Low confidence -> abstain and escalate to staff
    if lang == "Kannada":
        fallback_msg = (
            "ಕ್ಷಮಿಸಿ, ಅನುಮೋದಿತ FAQ ಗಳಲ್ಲಿ ಈ ಪ್ರಶ್ನೆಗೆ ನಿಖರವಾದ ಉತ್ತರ ಸಿಗಲಿಲ್ಲ (ಕಡಿಮೆ ವಿಶ್ವಾಸಾರ್ಹತೆ). "
            "ಊಹಿಸಿ ಉತ್ತರಿಸುವ ಬದಲು, ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಪರಿಶೀಲನೆಗಾಗಿ ಕಾಲೇಜು ಸಿಬ್ಬಂದಿಗೆ ಕಳುಹಿಸಲಾಗಿದೆ."
        )
    elif lang == "Kanglish":
        fallback_msg = (
            "Kshamisi, approved college FAQs nalli ee prashnege nikhara uttara sigalilla (Low confidence). "
            "Guess madi uttara koduv ಬದಲು, nimma prashneyanna review ge College Staff ge kalisiddene."
        ).replace("ಬದಲು", "badalu")
    else:
        fallback_msg = (
            "I could not find a high-confidence answer in the approved college FAQs. "
            "Instead of guessing, I have escalated your question to college staff for review."
        )
    return AgentResult(
        language=lang,
        answer=fallback_msg,
        source_id="",
        source_title="",
        source_ref="",
        confidence_label="Low",
        confidence_score=score,
        escalated=True,
        escalation_reason="Low confidence: no strong match in approved FAQs",
        priority="Normal",
        engine_used=engine,
    )
