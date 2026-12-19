"""Bounded Customer Q&A Assistant (strictly scoped to `CustomerView` only).

Guardrails enforced:
1. Accepts ONLY `CustomerView` — physically isolated from `CreditOfficerView`,
   `StatisticalPDResult`, WOE values, and `credit_policy.yaml` thresholds.
2. Uses `GEMINI_CHAT_MODEL` (`gemini-2.5-flash-lite`) when `GEMINI_API_KEY` is set,
   with a deterministic offline assistant so tests and local demos always work.
3. Never discloses internal scores/rules and never promises loan approval.
"""

from __future__ import annotations

import os

from tracepd.pii.scrubber import scrub_text
from tracepd.schemas import CustomerView


def _has_live_api_key(explicit_key: str | None = None) -> bool:
    key = (explicit_key or os.getenv("GEMINI_API_KEY", "")).strip()
    return bool(key) and key != "your_gemini_api_key_here"


def build_customer_chat_system_prompt(customer_view: CustomerView) -> str:
    """Build the strictly isolated system prompt containing ONLY `CustomerView` JSON."""
    return (
        "You are TracePD's helpful Customer Guidance Assistant.\n"
        "STRICT RULES:\n"
        "1. Answer ONLY using the CustomerView JSON provided below.\n"
        "2. You do NOT have access to internal credit scores, Probability of Default (PD), "
        "or internal bank cutoff thresholds. If the customer asks for their PD score, "
        "risk band, or internal policy cutoffs, politely explain that internal bank risk "
        "scores are confidential, and focus on their plain-language reasons and next steps.\n"
        "3. NEVER promise or guarantee loan approval — always note that options shown are "
        "guidance to strengthen eligibility and remain subject to standard verification.\n"
        "4. Keep answers concise (2–5 sentences), clear, and respectful.\n\n"
        f"CustomerView JSON:\n{customer_view.model_dump_json(indent=2)}"
    )


def _offline_customer_reply(customer_view: CustomerView, question: str) -> str:
    q = question.lower()

    if any(tok in q for tok in ("pd", "probability of default", "score", "cutoff", "woe", "internal rule")):
        return (
            "Internal risk scores and policy cutoffs are not part of your customer summary, "
            f"so I can only share the plain-language assessment: {customer_view.plain_language_summary} "
            f"{customer_view.disclaimer}"
        )

    if any(tok in q for tok in ("guarantee", "promised", "100%", "surely approve", "will i definitely")):
        return (
            "No option guarantees automatic loan approval — all applications remain subject to "
            "final verification. However, following the suggested ways forward can help align "
            "your request with your monthly cash flow."
        )

    if customer_view.ways_forward and any(
        tok in q for tok in ("what can i do", "next", "way forward", "path", "option", "improve", "reduce", "emi", "eligib")
    ):
        bullets = " ".join(
            f"({idx}) {p.action_summary}" for idx, p in enumerate(customer_view.ways_forward, start=1)
        )
        return f"Here are your actionable options: {bullets} {customer_view.disclaimer}"

    if customer_view.customer_reasons and any(tok in q for tok in ("why", "reason", "what happened", "status", "upload", "document")):
        reasons = " ".join(customer_view.customer_reasons)
        return f"{customer_view.status_headline}: {reasons} {customer_view.disclaimer}"

    parts = [customer_view.plain_language_summary]
    if customer_view.customer_reasons:
        parts.append("Key points: " + " ".join(customer_view.customer_reasons))
    if customer_view.ways_forward:
        parts.append(
            "Suggested next steps: "
            + "; ".join(p.action_summary for p in customer_view.ways_forward)
        )
    parts.append(customer_view.disclaimer)
    return " ".join(parts)


def answer_customer_question(
    customer_view: CustomerView,
    question: str,
    *,
    prefer_live_gemini: bool = True,
    api_key: str | None = None,
) -> str:
    """Answer a customer's question grounded strictly on `CustomerView`."""
    clean_question = scrub_text(question.strip())
    if not clean_question:
        return customer_view.plain_language_summary

    if not prefer_live_gemini or not _has_live_api_key(api_key):
        return _offline_customer_reply(customer_view, clean_question)

    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types

    resolved_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    configured_model = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite")
    candidate_models = list(
        dict.fromkeys([configured_model, "gemini-3.5-flash-lite", "gemini-helium", "gemini-2.5-flash-lite"])
    )

    sys_prompt = build_customer_chat_system_prompt(customer_view)
    client = genai.Client(api_key=resolved_key)
    for model_id in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=clean_question,
                config=types.GenerateContentConfig(
                    system_instruction=sys_prompt,
                    temperature=0.1,
                    max_output_tokens=300,
                ),
            )
            reply_text = (response.text or "").strip()
            if reply_text:
                return scrub_text(reply_text)
        except (genai_errors.APIError, ValueError, OSError):
            continue

    return _offline_customer_reply(customer_view, clean_question)
