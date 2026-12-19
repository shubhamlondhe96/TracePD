"""Bounded Multilingual Customer Q&A Assistant with Dynamic Non-Repeating Suggestions.

Guardrails enforced:
1. Accepts ONLY `CustomerView` (plus optional customer-safe Bank Offer summary) — physically
   isolated from `CreditOfficerView`, `StatisticalPDResult`, WOE values, and policy cutoffs.
2. Supports English (`en`), Hindi (`hi`), Marathi (`mr`), Tamil (`ta`), and Telugu (`te`).
3. Dynamically rotates suggested follow-up questions based on application outcome and
   already-asked questions so the chat NEVER loops the same chips.
4. Never discloses internal scores/rules and never promises loan approval.
"""

from __future__ import annotations

import os
from typing import Literal

from tracepd.pii.scrubber import scrub_text
from tracepd.schemas import CustomerView

SupportedLanguage = Literal["en", "hi", "mr", "ta", "te"]

LANGUAGE_NAMES: dict[str, str] = {
    "en": "English",
    "hi": "Hindi (हिन्दी)",
    "mr": "Marathi (मराठी)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
}

# Stage-aware question pools so chips adapt to outcome and NEVER repeat already-asked items
_QUESTION_POOLS: dict[str, dict[str, list[str]]] = {
    "en": {
        "has_ways": [
            "What are my concrete options to qualify?",
            "How does reducing my loan amount help?",
            "What proof do I share if I close one existing EMI?",
            "Can I accept the bank's Plan A offer directly?",
            "What is my internal PD score and bank cutoff?",
            "If I follow Option 1, is loan approval 100% guaranteed?",
        ],
        "needs_docs": [
            "Why was my application sent for specialist review?",
            "Which documents should I re-upload right now?",
            "How do I upload a clearer payslip and 3-month bank statement?",
            "Did the bank reject my loan or is it still open?",
            "What is my internal PD score?",
        ],
        "approved": [
            "What happens next for final verification?",
            "Which KYC or employment documents should I keep ready?",
            "Can I still adjust my loan amount or tenure?",
            "Is this final loan approval 100% guaranteed right now?",
            "What is my internal PD risk score?",
        ],
    },
    "hi": {
        "has_ways": [
            "पात्रता बढ़ाने के लिए मेरे पास क्या विकल्प हैं?",
            "लोन राशि कम करने से कैसे मदद मिलेगी?",
            "एक मौजूदा EMI बंद करने पर मुझे क्या प्रमाण देना होगा?",
            "मेरा आंतरिक PD स्कोर क्या है?",
            "क्या विकल्प 1 चुनने पर लोन 100% पक्का हो जाएगा?",
        ],
        "needs_docs": [
            "मेरे दस्तावेज़ दोबारा अपलोड करने की आवश्यकता क्यों है?",
            "मुझे कौन-सी साफ़ सैलरी स्लिप और बैंक स्टेटमेंट अपलोड करनी चाहिए?",
            "क्या मेरा लोन रिजेक्ट हुआ है या समीक्षा में है?",
            "मेरा आंतरिक PD स्कोर क्या है?",
        ],
        "approved": [
            "अंतिम सत्यापन के लिए अगला कदम क्या है?",
            "मुझे कौन से KYC दस्तावेज़ तैयार रखने चाहिए?",
            "क्या मेरा लोन 100% गारंटीड अप्रूव हो गया है?",
        ],
    },
    "mr": {
        "has_ways": [
            "पात्रता सुधारण्यासाठी माझ्याकडे कोणते पर्याय आहेत?",
            "कर्जाची रक्कम कमी केल्याने कशी मदत होईल?",
            "एक चालू EMI बंद केल्यास कोणते कागदपत्र द्यावे लागेल?",
            "माझा अंतर्गत PD स्कोअर किती आहे?",
            "पर्याय १ निवडल्यास कर्ज १००% मंजूर होईल का?",
        ],
        "needs_docs": [
            "माझी कागदपत्रे पुन्हा अपलोड करण्याची गरज का आहे?",
            "कोणती स्पष्ट पगार स्लिप आणि बँक स्टेटमेंट अपलोड करावी?",
            "माझा अर्ज नाकारला गेला आहे की तपासणीत आहे?",
        ],
        "approved": [
            "अंतिम पडताळणीसाठी पुढील पाऊल काय आहे?",
            "कोणती KYC कागदपत्रे तयार ठेवावीत?",
            "हे कर्ज १००% गॅरंटीने मंजूर झाले आहे का?",
        ],
    },
    "ta": {
        "has_ways": [
            "தகுதியை மேம்படுத்த எனக்கு என்ன வழிகள் உள்ளன?",
            "கடன் தொகையை குறைப்பது எப்படி உதவும்?",
            "ஒரு EMI-ஐ முடித்தால் என்ன சான்று அளிக்க வேண்டும்?",
            "எனது உள் PD மதிப்பெண் என்ன?",
        ],
        "needs_docs": [
            "நான் ஏன் தெளிவான ஆவணங்களை மீண்டும் பதிவேற்ற வேண்டும்?",
            "எந்த சம்பளச் சீட்டு மற்றும் வங்கி அறிக்கையை பதிவேற்ற வேண்டும்?",
        ],
        "approved": [
            "இறுதி சரிபார்ப்புக்கான அடுத்த படி என்ன?",
            "எந்த KYC ஆவணங்களை தயாராக வைத்திருக்க வேண்டும்?",
        ],
    },
    "te": {
        "has_ways": [
            "అర్హత పొందడానికి నాకు ఉన్న మార్గాలు ఏమిటి?",
            "లోన్ మొత్తాన్ని తగ్గించడం ఎలా సహాయపడుతుంది?",
            "ఒక EMI మూసివేస్తే ఏ రుజువు సమర్పించాలి?",
            "నా అంతర్గత PD స్కోరు ఎంత?",
        ],
        "needs_docs": [
            "నేను స్పష్టమైన పత్రాలను మళ్లీ ఎందుకు అప్‌లోడ్ చేయాలి?",
            "ఏ పేస్లిప్ మరియు బ్యాంక్ స్టేట్‌మెంట్ అప్‌లోడ్ చేయాలి?",
        ],
        "approved": [
            "తుది ధృవీకరణకు తదుపరి దశ ఏమిటి?",
            "ఏ KYC పత్రాలను సిద్ధంగా ఉంచుకోవాలి?",
        ],
    },
}


def _has_live_api_key(explicit_key: str | None = None) -> bool:
    key = (explicit_key or os.getenv("GEMINI_API_KEY", "")).strip()
    return bool(key) and key != "your_gemini_api_key_here"


def select_next_suggestions(
    customer_view: CustomerView,
    *,
    asked_questions: list[str] | None = None,
    language: SupportedLanguage = "en",
    limit: int = 3,
) -> list[str]:
    """Pick up to `limit` unasked, stage-relevant follow-up questions in `language`."""
    asked_norm = {q.strip().lower() for q in (asked_questions or []) if q.strip()}

    if customer_view.ways_forward:
        bucket = "has_ways"
    elif any(
        kw in customer_view.status_headline.lower()
        for kw in ("clearer", "specialist", "review", "action needed")
    ):
        bucket = "needs_docs"
    else:
        bucket = "approved"

    lang_map = _QUESTION_POOLS.get(language, _QUESTION_POOLS["en"])
    pool = lang_map.get(bucket, _QUESTION_POOLS["en"][bucket])
    remaining = [q for q in pool if q.strip().lower() not in asked_norm]
    return remaining[:limit]


def build_customer_chat_system_prompt(
    customer_view: CustomerView,
    *,
    language: SupportedLanguage = "en",
    customer_offer_note: str | None = None,
) -> str:
    """Build strictly isolated system prompt containing ONLY `CustomerView` JSON."""
    lang_label = LANGUAGE_NAMES.get(language, "English")
    offer_section = (
        f"\nActive Bank Counter-Offer / Message for Customer:\n{scrub_text(customer_offer_note)}\n"
        if customer_offer_note
        else ""
    )
    return (
        "You are TracePD's warm, helpful Customer Guidance Assistant.\n"
        f"CRITICAL LANGUAGE RULE: Write your ENTIRE response strictly in {lang_label} "
        "(using native script for Hindi/Marathi/Tamil/Telugu), even if the user's question "
        "is typed in English or Romanized letters.\n"
        "STRICT GUARDRAILS:\n"
        "1. Answer ONLY using the CustomerView JSON (and active customer offer if present) below.\n"
        "2. You do NOT have access to internal credit scores, Probability of Default (PD), "
        "WOE values, or internal bank cutoff thresholds. If asked for PD score or cutoffs, "
        "politely explain internal risk scores are confidential and share their plain-language "
        "reasons and ways forward.\n"
        "3. NEVER promise or guarantee 100% loan approval — always note options help strengthen "
        "eligibility subject to standard verification.\n"
        "4. If document re-upload is needed, guide the customer to use the 'Upload Clearer "
        "Documents' box right on their screen.\n"
        "5. Keep answers concise (2–4 sentences) and easy to understand.\n"
        f"{offer_section}\n"
        f"CustomerView JSON:\n{customer_view.model_dump_json(indent=2)}"
    )


def _offline_multilingual_prefix(language: SupportedLanguage, kind: str) -> str:
    prefixes: dict[str, dict[str, str]] = {
        "hi": {
            "pd": "आंतरिक क्रेडिट जोखिम स्कोर (PD) और बैंक कटऑफ गोपनीय होते हैं, इसलिए वे ग्राहक सारांश में शामिल नहीं हैं। ",
            "guar": "कोई भी विकल्प 100% स्वतः लोन स्वीकृति की गारंटी नहीं देता — अंतिम सत्यापन आवश्यक होता है। ",
            "ways": "पात्रता बेहतर बनाने के लिए आपके मुख्य विकल्प हैं: ",
            "docs": "कृपया स्क्रीन पर दिए गए 'Upload Clearer Documents' बॉक्स से स्पष्ट सैलरी स्लिप (PDF/PNG) और कम से कम 3 महीने का बैंक स्टेटमेंट अपलोड करें। ",
            "gen": "आपके आवेदन का सारांश: ",
        },
        "mr": {
            "pd": "अंतर्गत जोखीम स्कोअर (PD) आणि बँक निकष गोपनीय असतात, त्यामुळे ते ग्राहक सारांशात दाखवले जात नाहीत. ",
            "guar": "कोणताही पर्याय १००% कर्ज मंजुरीची हमी देत नाही — अंतिम पडताळणी आवश्यक असते. ",
            "ways": "तुमची पात्रता सुधारण्यासाठी उपलब्ध पर्याय: ",
            "docs": "कृपया स्क्रीनवरील 'Upload Clearer Documents' मधून स्पष्ट पगार स्लिप आणि किमान ३ महिन्यांचे बँक स्टेटमेंट अपलोड करा. ",
            "gen": "तुमच्या अर्जाचा गोषवारा: ",
        },
        "ta": {
            "pd": "உள் இடர் மதிப்பெண்கள் (PD) மற்றும் வங்கி வரம்புகள் ரகசியமானவை. ",
            "guar": "எந்த விருப்பமும் 100% உடனடி கடன் ஒப்புதலை உறுதியளிக்காது — இறுதி சரிபார்ப்பு தேவை. ",
            "ways": "உங்கள் தகுதியை மேம்படுத்த வழிகள்: ",
            "docs": "திரையில் உள்ள ஆவணப் பதிவேற்றப் பெட்டியின் மூலம் தெளிவான சம்பளச் சீட்டு மற்றும் 3 மாத வங்கி அறிக்கையை பதிவேற்றவும். ",
            "gen": "உங்கள் விண்ணப்பச் சுருக்கம்: ",
        },
        "te": {
            "pd": "అంతర్గత రిస్క్ స్కోర్లు (PD) మరియు బ్యాంక్ కటాఫ్‌లు గోప్యమైనవి. ",
            "guar": "ఏ ఎంపిక కూడా 100% లోన్ ఆమోదానికి హామీ ఇవ్వదు — తుది ధృవీకరణ అవసరం. ",
            "ways": "మీ అర్హతను మెరుగుపరచుకోవడానికి మార్గాలు: ",
            "docs": "దయచేసి స్క్రీన్‌పై ఉన్న అప్‌లోడ్ బాక్స్ ద్వారా స్పష్టమైన పేస్లిప్ మరియు 3 నెలల బ్యాంక్ స్టేట్‌మెంట్ అప్‌లోడ్ చేయండి. ",
            "gen": "మీ దరఖాస్తు సారాంశం: ",
        },
    }
    return prefixes.get(language, {}).get(kind, "")


def _offline_customer_reply(
    customer_view: CustomerView,
    question: str,
    *,
    language: SupportedLanguage = "en",
    customer_offer_note: str | None = None,
) -> str:
    q = question.lower()

    if any(
        tok in q
        for tok in ("pd", "probability of default", "score", "cutoff", "woe", "internal rule", "स्कोअर", "स्कोर", "மதிப்பெண்", "స్కోరు")
    ):
        lead = _offline_multilingual_prefix(language, "pd")
        if lead:
            return f"{lead}{customer_view.plain_language_summary}"
        return (
            "Internal risk scores and policy cutoffs are not part of your customer summary, "
            f"so I can only share the plain-language assessment: {customer_view.plain_language_summary} "
            f"{customer_view.disclaimer}"
        )

    if any(
        tok in q
        for tok in ("guarantee", "promised", "100%", "surely approve", "पक्का", "मंजूर होईल का", "गारंटी")
    ):
        lead = _offline_multilingual_prefix(language, "guar")
        if lead:
            return f"{lead}{customer_view.disclaimer}"
        return (
            "No option guarantees automatic loan approval — all applications remain subject to "
            "final verification. However, following the suggested ways forward can help align "
            "your request with your monthly cash flow."
        )

    if any(tok in q for tok in ("upload", "clearer", "payslip", "अपलोड", "कागदपत्रे", "दस्तावेज़", "பதிவேற்ற", "అప్‌లోడ్")):
        lead = _offline_multilingual_prefix(language, "docs")
        if lead:
            return lead
        return (
            "You can upload a clearer payslip (PDF/PNG/JPG) and at least 3 months of bank "
            "statement transactions directly using the 'Re-Upload Documents' panel on this page — "
            "your application has NOT been rejected and will be re-checked immediately."
        )

    if customer_offer_note and any(tok in q for tok in ("offer", "plan a", "accept", "bank")):
        return (
            f"The credit team shared this option with you: {scrub_text(customer_offer_note)} "
            "You can click 'Accept Offer' right on your screen to apply these terms."
        )

    if customer_view.ways_forward and any(
        tok in q
        for tok in (
            "what can i do",
            "next",
            "way forward",
            "path",
            "option",
            "improve",
            "reduce",
            "emi",
            "eligib",
            "विकल्प",
            "पर्याय",
            "मदद",
            "मदत",
            "வழிகள்",
            "మార్గాలు",
        )
    ):
        bullets = " ".join(
            f"({idx}) {p.action_summary}" for idx, p in enumerate(customer_view.ways_forward, start=1)
        )
        lead = _offline_multilingual_prefix(language, "ways") or "Here are your actionable options: "
        return f"{lead}{bullets} {customer_view.disclaimer}"

    if customer_view.customer_reasons and any(tok in q for tok in ("why", "reason", "what happened", "status", "क्यों", "का")):
        reasons = " ".join(customer_view.customer_reasons)
        return f"{customer_view.status_headline}: {reasons} {customer_view.disclaimer}"

    lead = _offline_multilingual_prefix(language, "gen")
    parts = [f"{lead}{customer_view.plain_language_summary}"]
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
    language: SupportedLanguage = "en",
    customer_offer_note: str | None = None,
) -> str:
    """Answer a customer's question grounded strictly on `CustomerView` in `language`."""
    clean_question = scrub_text(question.strip())
    if not clean_question:
        return customer_view.plain_language_summary

    if not prefer_live_gemini or not _has_live_api_key(api_key):
        return _offline_customer_reply(
            customer_view,
            clean_question,
            language=language,
            customer_offer_note=customer_offer_note,
        )

    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types

    resolved_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    configured_model = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite")
    candidate_models = list(
        dict.fromkeys([configured_model, "gemini-3.5-flash-lite", "gemini-helium", "gemini-2.5-flash-lite"])
    )

    sys_prompt = build_customer_chat_system_prompt(
        customer_view, language=language, customer_offer_note=customer_offer_note
    )
    client = genai.Client(api_key=resolved_key)
    for model_id in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_id,
                contents=clean_question,
                config=types.GenerateContentConfig(
                    system_instruction=sys_prompt,
                    temperature=0.1,
                    max_output_tokens=320,
                ),
            )
            reply_text = (response.text or "").strip()
            if reply_text:
                return scrub_text(reply_text)
        except (genai_errors.APIError, ValueError, OSError):
            continue

    return _offline_customer_reply(
        customer_view,
        clean_question,
        language=language,
        customer_offer_note=customer_offer_note,
    )
