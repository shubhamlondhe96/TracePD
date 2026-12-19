"""Customer-safe multilingual localization (`en`, `hi`, `mr`, `ta`, `te`) for `CustomerView`.

Translates headlines, summaries, reason bullets, What-If action paths, and disclaimers
deterministically in <1ms without re-running document extraction or changing Application IDs.
"""

from __future__ import annotations

from tracepd.schemas import CustomerView, DecisionOutcome, WhatIfPath

_HEADLINES: dict[str, dict[DecisionOutcome, str]] = {
    "hi": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: "अंतिम क्रेडिट सत्यापन के लिए तैयार",
        DecisionOutcome.MANUAL_REVIEW: "कार्रवाई आवश्यक: स्पष्ट दस्तावेज़ अपलोड करें",
        DecisionOutcome.DECLINE_WITH_PATH: "वर्तमान शर्तों पर पात्र नहीं — आगे बढ़ने के विकल्प नीचे देखें",
    },
    "mr": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: "अंतिम क्रेडिट पडताळणीसाठी तयार",
        DecisionOutcome.MANUAL_REVIEW: "कृती आवश्यक: स्पष्ट कागदपत्रे अपलोड करा",
        DecisionOutcome.DECLINE_WITH_PATH: "सध्याच्या अटींवर पात्र नाही — पात्रतेसाठी खालील पर्याय पहा",
    },
    "ta": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: "இறுதி கடன் சரிபார்ப்புக்கு தயார்",
        DecisionOutcome.MANUAL_REVIEW: "நடவடிக்கை தேவை: தெளிவான ஆவணங்களை பதிவேற்றவும்",
        DecisionOutcome.DECLINE_WITH_PATH: "தற்போதைய விதிமுறைகளில் தகுதி இல்லை — முன்னேறும் வழிகள் கீழே உள்ளன",
    },
    "te": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: "తుది క్రెడిట్ ధృవీకరణకు సిద్ధంగా ఉంది",
        DecisionOutcome.MANUAL_REVIEW: "చర్య అవసరం: స్పష్టమైన పత్రాలను అప్‌లోడ్ చేయండి",
        DecisionOutcome.DECLINE_WITH_PATH: "ప్రస్తుత నిబంధనలపై అర్హత లేదు — ముందుకు వెళ్లే మార్గాలు క్రింద చూడండి",
    },
}

_SUMMARIES: dict[str, dict[DecisionOutcome, str]] = {
    "hi": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: (
            "आपकी सैलरी स्लिप और बैंक स्टेटमेंट का कैश-फ़्लो आपके आवेदन से मेल खाता है। "
            "आपका अनुरोध अंतिम सत्यापन के लिए आगे बढ़ गया है — कृपया अपने KYC दस्तावेज़ तैयार रखें।"
        ),
        DecisionOutcome.MANUAL_REVIEW: (
            "हमने कोई स्वतः अस्वीकृति या अनुमानित निर्णय नहीं लिया है। मूल्यांकन पूरा करने के लिए "
            "कृपया स्पष्ट सैलरी स्लिप और 3 महीने का बैंक स्टेटमेंट अपलोड करें।"
        ),
        DecisionOutcome.DECLINE_WITH_PATH: (
            "आपके मासिक कैश-फ़्लो दायित्वों के आधार पर अभी यही लोन शर्तें उपलब्ध नहीं हैं, "
            "लेकिन पात्रता प्राप्त करने के लिए नीचे दिए गए विकल्पों में से किसी एक को चुनें।"
        ),
    },
    "mr": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: (
            "तुमची पगार स्लिप आणि बँक स्टेटमेंटमधील जमा रक्कम तुमच्या अर्जाशी जुळते. "
            "तुमचा अर्ज अंतिम पडताळणीसाठी पुढे गेला आहे — कृपया KYC कागदपत्रे तयार ठेवा."
        ),
        DecisionOutcome.MANUAL_REVIEW: (
            "आम्ही तुमचा अर्ज नाकारलेला नाही किंवा कोणताही अंदाजे निर्णय घेतलेला नाही. "
            "पुढील तपासणीसाठी कृपया स्पष्ट पगार स्लिप आणि ३ महिन्यांचे बँक स्टेटमेंट अपलोड करा."
        ),
        DecisionOutcome.DECLINE_WITH_PATH: (
            "सध्याच्या मासिक परतफेडीच्या जबाबदाऱ्यांमुळे हीच रक्कम देता येत नाही, "
            "परंतु पात्रता मिळवण्यासाठी खालील सोप्या पर्यायांपैकी एक निवडा."
        ),
    },
    "ta": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: (
            "உங்கள் சம்பளச் சீட்டு மற்றும் வங்கி அறிக்கை விவரங்கள் விண்ணப்பத்துடன் பொருந்துகின்றன. "
            "உங்கள் விண்ணப்பம் இறுதி சரிபார்ப்புக்கு நகர்ந்துள்ளது — KYC ஆவணங்களை தயாராக வைக்கவும்."
        ),
        DecisionOutcome.MANUAL_REVIEW: (
            "நாங்கள் எந்த ஊக முடிவையும் எடுக்கவில்லை, உங்கள் விண்ணப்பத்தை நிராகரிக்கவும் இல்லை. "
            "மதிப்பீடு செய்ய தெளிவான சம்பளச் சீட்டு மற்றும் 3 மாத வங்கி அறிக்கையை பதிவேற்றவும்."
        ),
        DecisionOutcome.DECLINE_WITH_PATH: (
            "உங்கள் மாதாந்திர பணப்புழக்க கடமைகளின் அடிப்படையில் தற்போதைய தொகையை வழங்க இயலாது, "
            "ஆனால் தகுதியை மேம்படுத்த கீழே உள்ள வழிகளைப் பயன்படுத்தலாம்."
        ),
    },
    "te": {
        DecisionOutcome.PASS_TO_POLICY_APPROVAL: (
            "మీ పేస్లిప్ మరియు బ్యాంక్ స్టేట్‌మెంట్ వివరాలు మీ దరఖాస్తుతో సరిపోలాయి. "
            "మీ అభ్యర్థన తుది ధృవీకరణకు చేరింది — దయచేసి KYC పత్రాలను సిద్ధంగా ఉంచుకోండి."
        ),
        DecisionOutcome.MANUAL_REVIEW: (
            "మేము మీ దరఖాస్తును తిరస్కరించలేదు మరియు ఎలాంటి ఊహాత్మక నిర్ణయం తీసుకోలేదు. "
            "సమీక్షించడానికి స్పష్టమైన పేస్లిప్ మరియు 3 నెలల బ్యాంక్ స్టేట్‌మెంట్ అప్‌లోడ్ చేయండి."
        ),
        DecisionOutcome.DECLINE_WITH_PATH: (
            "మీ నెలవారీ చెల్లింపుల ఆధారంగా ప్రస్తుత నిబంధనలపై లోన్ ఇవ్వలేము, "
            "కానీ అర్హత పొందడానికి క్రింద ఉన్న మార్గాలను ఎంచుకోవచ్చు."
        ),
    },
}

_DISCLAIMERS: dict[str, str] = {
    "hi": "प्रस्तुत दस्तावेज़ों पर आधारित सांकेतिक मूल्यांकन। दिखाए गए विकल्प पात्रता सुधारने के लिए मार्गदर्शन हैं, लोन स्वीकृति की गारंटी नहीं।",
    "mr": "सादर केलेल्या कागदपत्रांवर आधारित प्राथमिक मूल्यांकन. हे पर्याय पात्रता सुधारण्यासाठी मार्गदर्शन आहेत, कर्ज मंजुरीची हमी नाही.",
    "ta": "சமர்ப்பிக்கப்பட்ட ஆவணங்களின் அடிப்படையிலான மதிப்பீடு. காட்டப்படும் வழிகள் தகுதியை மேம்படுத்தும் வழிகாட்டுதலே தவிர, கடன் ஒப்புதல் உத்தரவாதம் அல்ல.",
    "te": "సమర్పించిన పత్రాల ఆధారంగా ప్రాథమిక అంచనా. చూపిన ఎంపికలు అర్హతను మెరుగుపరిచే మార్గదర్శకాలు మాత్రమే, లోన్ ఆమోద హామీ కాదు.",
}

_REASON_SUBSTRING_TRANSLATIONS: dict[str, list[tuple[str, str]]] = {
    "hi": [
        ("could not clearly read", "हम आपकी सैलरी स्लिप को स्पष्ट रूप से नहीं पढ़ सके। कृपया साफ़ PDF या फोटो अपलोड करें।"),
        ("at least 3 months", "नियमित कैश-फ़्लो सत्यापित करने के लिए कम से कम 3 महीने का बैंक स्टेटमेंट आवश्यक है।"),
        ("did not match closely", "सैलरी स्लिप और बैंक सैलरी क्रेडिट में अंतर पाया गया, इसलिए विशेषज्ञ समीक्षा करेंगे।"),
        ("recurring monthly repayments", "बैंक स्टेटमेंट में चल रही मासिक किस्तों (EMI) के कारण नई किस्त के लिए कम गुंजाइश बचती है।"),
        ("monthly installment for the requested amount is higher", "अनुरोधित लोन की मासिक किस्त आपके वर्तमान मासिक कैश-फ़्लो की तुलना में अधिक है।"),
        ("overall cash-flow stability", "समग्र कैश-फ़्लो स्थिरता और बचत बफर के आधार पर अभी ये शर्तें उपलब्ध नहीं हैं।"),
        ("routed to a credit specialist", "आपके आवेदन को क्रेडिट विशेषज्ञ के पास समीक्षा के लिए भेजा गया है।"),
    ],
    "mr": [
        ("could not clearly read", "तुमची पगार स्लिप स्पष्ट वाचता आली नाही. कृपया स्पष्ट PDF किंवा फोटो अपलोड करा."),
        ("at least 3 months", "नियमित उत्पन्न तपासण्यासाठी किमान ३ महिन्यांचे बँक स्टेटमेंट आवश्यक आहे."),
        ("did not match closely", "पगार स्लिप आणि बँकेतील जमा पगार यामध्ये तफावत असल्याने तज्ज्ञ तपासणी करतील."),
        ("recurring monthly repayments", "बँक खात्यातील चालू मासिक हप्त्यांमुळे (EMI) नवीन कर्जाच्या हप्त्यासाठी कमी जागा शिल्लक राहते."),
        ("monthly installment for the requested amount is higher", "मागितलेल्या रकमेचा मासिक हप्ता तुमच्या मासिक उत्पन्नाच्या तुलनेत जास्त आहे."),
        ("overall cash-flow stability", "एकूण कॅश-फ्लो स्थिरता आणि शिल्लक रकमेच्या आधारे सध्या या अटी देता येत नाहीत."),
        ("routed to a credit specialist", "तुमचा अर्ज तपासणीसाठी क्रेडिट तज्ज्ञाकडे पाठवला आहे."),
    ],
    "ta": [
        ("could not clearly read", "உங்கள் சம்பளச் சீட்டை தெளிவாகப் படிக்க முடியவில்லை. தெளிவான PDF அல்லது படத்தை பதிவேற்றவும்."),
        ("at least 3 months", "வழக்கமான வருமானத்தை சரிபார்க்க குறைந்தது 3 மாத வங்கி அறிக்கை தேவை."),
        ("did not match closely", "சம்பளச் சீட்டு மற்றும் வங்கி வரவு வேறுபடுவதால் நிபுணர் ஆய்வு செய்வார்."),
        ("recurring monthly repayments", "வங்கி பரிவர்த்தனைகளில் உள்ள மாதாந்திர EMI-களால் புதிய தவணைக்கு குறைவான இடமே உள்ளது."),
        ("monthly installment for the requested amount is higher", "கோரப்பட்ட தொகைக்கான மாதாந்திர தவணை உங்கள் தற்போதைய பணப்புழக்கத்தை விட அதிகமாக உள்ளது."),
        ("overall cash-flow stability", "பணப்புழக்க நிலைத்தன்மையின் அடிப்படையில் தற்போதைய விதிமுறைகளை வழங்க இயலாது."),
        ("routed to a credit specialist", "உங்கள் விண்ணப்பம் கடன் நிபுணரின் ஆய்வுக்கு அனுப்பப்பட்டுள்ளது."),
    ],
    "te": [
        ("could not clearly read", "మీ పేస్లిప్ స్పష్టంగా కనిపించలేదు. దయచేసి స్పష్టమైన PDF లేదా చిత్రాన్ని అప్‌లోడ్ చేయండి."),
        ("at least 3 months", "నెలవారీ ఆదాయాన్ని నిర్ధారించడానికి కనీసం 3 నెలల బ్యాంక్ స్టేట్‌మెంట్ అవసరం."),
        ("did not match closely", "పేస్లిప్ మరియు బ్యాంక్ జీతం జమ మధ్య తేడా ఉన్నందున నిపుణులు పరిశీలిస్తారు."),
        ("recurring monthly repayments", "బ్యాంక్ లావాదేవీలలోని నెలవారీ EMIల వల్ల కొత్త లోన్ వాయిదాకు తక్కువ వెసులుబాటు ఉంది."),
        ("monthly installment for the requested amount is higher", "కోరిన మొత్తానికి నెలవారీ వాయిదా మీ ప్రస్తుత క్యాష్-ఫ్లో కంటే ఎక్కువగా ఉంది."),
        ("overall cash-flow stability", "మొత్తం క్యాష్-ఫ్లో స్థిరత్వం ఆధారంగా ప్రస్తుత నిబంధనలు అందుబాటులో లేవు."),
        ("routed to a credit specialist", "మీ దరఖాస్తు క్రెడిట్ నిపుణుల పరిశీలనకు పంపబడింది."),
    ],
}


def _localize_way_forward(path: WhatIfPath, language: str) -> WhatIfPath:
    amt = f"₹{path.recommended_loan_amount_inr:,.0f}" if path.recommended_loan_amount_inr else ""
    ten = str(path.recommended_tenure_months or "")
    clr = f"₹{path.obligation_to_clear_inr:,.0f}" if path.obligation_to_clear_inr else ""
    low = path.action_summary.lower()

    if path.obligation_to_clear_inr:
        templates = {
            "hi": f"{amt} के लोन की पात्रता पाने के लिए अपनी एक मौजूदा {clr}/माह की EMI बंद करें और क्लोज़र प्रमाण साझा करें।",
            "mr": f"{amt} कर्जासाठी पात्र होण्याकरिता तुमचा एक चालू {clr}/महिना EMI बंद करा आणि क्लोजर प्रमाणपत्र जोडा.",
            "ta": f"{amt} கடனுக்குத் தகுதி பெற, தற்போதைய {clr}/மாத EMI ஒன்றை முடித்து அதற்கான சான்றைப் பகிரவும்.",
            "te": f"{amt} లోన్‌కు అర్హత పొందడానికి, ప్రస్తుత {clr}/నెల EMI ఒకదానిని మూసివేసి క్లోజర్ రుజువును అందించండి.",
        }
        summary = templates.get(language, path.action_summary)
    elif "extend repayment tenure" in low:
        templates = {
            "hi": f"पूरी {amt} राशि के लिए पुनर्भुगतान अवधि बढ़ाकर {ten} महीने करें ताकि मासिक किस्त कम हो सके।",
            "mr": f"पूर्ण {amt} रकमेसाठी परतफेडीचा कालावधी {ten} महिन्यांपर्यंत वाढवा जेणेकरून मासिक हप्ता कमी होईल.",
            "ta": f"முழு {amt} தொகைக்கும் திருப்பிச் செலுத்தும் காலத்தை {ten} மாதங்களாக நீட்டிக்கவும்.",
            "te": f"పూర్తి {amt} మొత్తానికి తిరిగి చెల్లించే వ్యవధిని {ten} నెలలకు పొడిగించండి.",
        }
        summary = templates.get(language, path.action_summary)
    elif path.recommended_loan_amount_inr:
        templates = {
            "hi": f"मासिक कैश-फ़्लो के अनुसार {ten} महीनों के लिए अनुरोधित लोन राशि घटाकर {amt} करें।",
            "mr": f"मासिक उत्पन्नानुसार {ten} महिन्यांसाठी कर्जाची रक्कम कमी करून {amt} निवडा.",
            "ta": f"மாதாந்திர பணப்புழக்கத்திற்கு ஏற்ப {ten} மாதங்களுக்கு கடன் தொகையை {amt} ஆகக் குறைக்கவும்.",
            "te": f"నెలవారీ క్యాష్-ఫ్లోకు సరిపోయేలా {ten} నెలలకు లోన్ మొత్తాన్ని {amt} కు తగ్గించండి.",
        }
        summary = templates.get(language, path.action_summary)
    else:
        summary = path.action_summary

    return WhatIfPath(
        action_summary=summary,
        recommended_loan_amount_inr=path.recommended_loan_amount_inr,
        recommended_tenure_months=path.recommended_tenure_months,
        obligation_to_clear_inr=path.obligation_to_clear_inr,
        resulting_foir=None,
    )


def localize_customer_view(
    customer_view: CustomerView,
    outcome: DecisionOutcome,
    language: str,
) -> CustomerView:
    """Return a localized copy of `CustomerView` for `hi`, `mr`, `ta`, `te` (`en` unchanged)."""
    if language == "en" or language not in _HEADLINES:
        return customer_view

    headline = _HEADLINES[language].get(outcome, customer_view.status_headline)
    summary = _SUMMARIES[language].get(outcome, customer_view.plain_language_summary)
    disclaimer = _DISCLAIMERS.get(language, customer_view.disclaimer)

    translated_reasons: list[str] = []
    pairs = _REASON_SUBSTRING_TRANSLATIONS.get(language, [])
    for r in customer_view.customer_reasons:
        low = r.lower()
        matched = next((msg for needle, msg in pairs if needle in low), r)
        if matched not in translated_reasons:
            translated_reasons.append(matched)

    localized_ways = [_localize_way_forward(w, language) for w in customer_view.ways_forward]

    return CustomerView(
        application_id=customer_view.application_id,
        status_headline=headline,
        plain_language_summary=summary,
        customer_reasons=translated_reasons,
        ways_forward=localized_ways,
        disclaimer=disclaimer,
    )
