"""Pre-AI PII redaction gate (PAN, Aadhaar, account numbers, IFSC, UPI, phone, email).

Every document snippet, JSON narration, and officer display string passes through
this module BEFORE reaching Gemini API or UI views.
"""

from __future__ import annotations

import io
import re
from typing import Any

from PIL import Image, ImageDraw

# Ordered carefully so emails/UPI/IFSC/PAN run before generic digit patterns
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_UPI_RE = re.compile(r"\b[A-Za-z0-9._-]{3,}@[A-Za-z]{2,}\b")
_PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.IGNORECASE)
_IFSC_RE = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", re.IGNORECASE)
_EMP_ID_RE = re.compile(r"\bEMP-[A-Z0-9]{3,10}\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_AADHAAR_GROUPED_RE = re.compile(r"\b\d{4}[\s-]\d{4}[\s-]\d{4}\b")
_LABELED_ACCT_RE = re.compile(
    r"(?:Bank\s*A/C|A/C|AC|ACCT|Account(?:\s*No\.?|\s*Number)?)\s*[:\-]?\s*\d{9,18}\b",
    re.IGNORECASE,
)
_LONG_DIGIT_ID_RE = re.compile(r"\b\d{10,18}\b")


def scrub_text(text: str) -> str:
    """Replace raw PII identifiers with deterministic placeholder tokens."""
    if not text:
        return text
    out = _EMAIL_RE.sub("[MASKED_EMAIL]", text)
    out = _UPI_RE.sub("[MASKED_UPI]", out)
    out = _PAN_RE.sub("[MASKED_PAN]", out)
    out = _IFSC_RE.sub("[MASKED_IFSC]", out)
    out = _EMP_ID_RE.sub("[MASKED_EMP_ID]", out)
    out = _LABELED_ACCT_RE.sub("AC [MASKED_ACCT]", out)
    out = _AADHAAR_GROUPED_RE.sub("[MASKED_AADHAAR]", out)
    out = _PHONE_RE.sub("[MASKED_PHONE]", out)
    out = _LONG_DIGIT_ID_RE.sub("[MASKED_ACCT]", out)
    return out


def scrub_json_obj(value: Any) -> Any:
    """Recursively scrub PII from strings inside dicts/lists while preserving numbers."""
    pii_keys = {"pan", "account_holder_pan", "aadhaar", "account_number", "ifsc", "phone", "email", "full_name"}
    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for k, v in value.items():
            if k.lower() in pii_keys and isinstance(v, str):
                cleaned[k] = f"[MASKED_{k.upper()}]"
            else:
                cleaned[k] = scrub_json_obj(v)
        return cleaned
    if isinstance(value, list):
        return [scrub_json_obj(item) for item in value]
    if isinstance(value, str):
        return scrub_text(value)
    return value


def redact_payslip_image_bytes(image_bytes: bytes) -> bytes:
    """Mask the personal-identifier header strip on payslip images before multimodal AI."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        rgb = img.convert("RGB")
        w, h = rgb.size
        # Standard payslip identity block sits between 22% and 34% vertical height
        draw = ImageDraw.Draw(rgb)
        y_top = int(h * 0.22)
        y_bot = int(h * 0.34)
        draw.rectangle([(int(w * 0.04), y_top), (int(w * 0.96), y_bot)], fill=(235, 238, 242))
        draw.text(
            (int(w * 0.06), y_top + 10),
            "[PII REDACTED BEFORE AI: NAME / EMP_ID / PAN / BANK_ACCT]",
            fill=(70, 80, 95),
        )
        buf = io.BytesIO()
        rgb.save(buf, format="PNG")
        return buf.getvalue()


def contains_unmasked_pii(text: str) -> bool:
    """Return True if any raw PAN, Aadhaar, IFSC, phone, email, or long account ID remains."""
    return any(
        pattern.search(text) is not None
        for pattern in (
            _EMAIL_RE,
            _PAN_RE,
            _IFSC_RE,
            _EMP_ID_RE,
            _PHONE_RE,
            _AADHAAR_GROUPED_RE,
            _LONG_DIGIT_ID_RE,
        )
    )
