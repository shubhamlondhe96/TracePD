const TOUR_STEPS = [
  {
    screen: "apply",
    stepLabel: "Guided Tour · Step 1 of 4",
    title: "1. Loan Application — Enter Any Fresh Profile (or Demo Preset)",
    desc: "Type any custom name, salary, EMI, and loan request right here. Upload your own PDF/PNG/CSV documents OR generate matching realistic documents automatically, then click Submit!",
  },
  {
    screen: "customer",
    stepLabel: "Guided Tour · Step 2 of 4",
    title: "2. Customer View — Plain Guidance, Plan-A Offers, Re-Upload & Voice",
    desc: "Customers see plain-language status, 1-click Plan-A offers sent by the Bank Officer, inline document re-upload, and neural voice + chat in English, हिन्दी, मराठी, தமிழ், and తెలుగు.",
  },
  {
    screen: "officer",
    stepLabel: "Guided Tour · Step 3 of 4",
    title: "3. Bank Officer View — Clean Underwriting & Plan-A Dispatch",
    desc: "Credit Officers review 3 crisp KPIs + organized sub-tabs, and can dispatch a 'Plan A Counter-Offer' or 'Request Clearer Docs' directly back to the Customer View!",
  },
  {
    screen: "governance",
    stepLabel: "Guided Tour · Step 4 of 4",
    title: "4. Model Validator View — Scorecard Audit, Monotonicity & MRM",
    desc: "Model Risk Officers inspect Holdout ROC-AUC (0.7215), KS (33.5%), D01–D10 Decile Lift, strict WOE monotonicity, and Champion vs. Tree Challenger benchmarks.",
  },
];

const WELCOME_PREFIX = {
  en: (name) => `Hi ${name}!`,
  hi: (name) => `नमस्ते ${name}!`,
  mr: (name) => `नमस्कार ${name}!`,
  ta: (name) => `வணக்கம் ${name}!`,
  te: (name) => `నమస్కారం ${name}!`,
};

const UI_I18N = {
  en: {
    nav1: "Loan Application",
    nav2: "Customer View",
    nav3: "Bank Officer View",
    nav4: "Model Validator View",
    applyTitle: "Personal Loan Application",
    applySub:
      "Enter any new applicant profile below — upload your own payslip & bank statement (PDF/PNG/JPG + JSON/CSV) or generate matching test documents on the fly. All personal IDs are masked before AI analysis.",
    submitBtn: "✨ Submit Loan Application →",
    lblApplicant: "APPLICANT",
    lblReqLoan: "REQUESTED LOAN & TENURE",
    lblEstEmi: "ESTIMATED MONTHLY INSTALLMENT",
    custSecTitle: "Your Assessment & Next Steps",
    custSecSub: "Plain-language guidance — zero internal bank scores or confusing jargon",
    waysHeading: "💡 Ways Forward — Click Any Option to Apply Instantly",
    chatTitle: "💬 TracePD Voice & Chat Assistant",
    chatSub: "Speak or type in English, हिन्दी, मराठी, தமிழ், or తెలుగు",
    autoSpeak: "Auto-speak replies",
    readAloud: "🔊 Read Aloud",
    listenBtn: "🔊 Listen",
    speakBtn: "🎤 Speak",
    sendBtn: "Send",
    chatPlaceholder: "Ask about your options, documents, or offer...",
    positiveFinding: (amt, m) =>
      `✓ Your verified monthly income and repayment buffer comfortably support ${amt} over ${m} months.`,
    applyWayBtn: (planChar) => `⚡ Apply Plan ${planChar} Now`,
    clearEmiBtn: (amt) => `⚡ Simulate Closing ${amt}/mo EMI`,
  },
  hi: {
    nav1: "लोन आवेदन",
    nav2: "ग्राहक दृश्य (Customer)",
    nav3: "बैंक अधिकारी दृश्य",
    nav4: "मॉडल सत्यापन दृश्य",
    applyTitle: "पर्सनल लोन आवेदन",
    applySub:
      "नीचे कोई भी नया आवेदक विवरण भरें — अपनी सैलरी स्लिप और बैंक स्टेटमेंट अपलोड करें या स्वतः टेस्ट दस्तावेज़ बनाएं। सभी व्यक्तिगत ID AI से पहले मास्क हो जाते हैं।",
    submitBtn: "✨ लोन आवेदन जमा करें →",
    lblApplicant: "आवेदक",
    lblReqLoan: "अनुरोधित लोन और अवधि",
    lblEstEmi: "अनुमानित मासिक किस्त (EMI)",
    custSecTitle: "आपका मूल्यांकन और अगले कदम",
    custSecSub: "सरल भाषा में मार्गदर्शन — कोई आंतरिक बैंक स्कोर या जटिल शब्द नहीं",
    waysHeading: "💡 आगे बढ़ने के विकल्प — तुरंत लागू करने के लिए क्लिक करें",
    chatTitle: "💬 TracePD वॉइस और चैट सहायक",
    chatSub: "हिन्दी, मराठी, तमिल, तेलुगु या अंग्रेज़ी में बोलें या टाइप करें",
    autoSpeak: "उत्तर स्वतः सुनाएं",
    readAloud: "🔊 ज़ोर से सुनें",
    listenBtn: "🔊 सुनें",
    speakBtn: "🎤 बोलें",
    sendBtn: "भेजें",
    chatPlaceholder: "अपने विकल्पों या दस्तावेज़ों के बारे में पूछें...",
    positiveFinding: (amt, m) =>
      `✓ आपकी सत्यापित मासिक आय और बचत बफर ${m} महीनों के लिए ${amt} के लोन का आसानी से समर्थन करते हैं।`,
    applyWayBtn: (planChar) => `⚡ प्लान ${planChar} अभी लागू करें`,
    clearEmiBtn: (amt) => `⚡ ${amt}/माह EMI बंद करना आज़माएं`,
  },
  mr: {
    nav1: "कर्ज अर्ज",
    nav2: "ग्राहक दृश्य (Customer)",
    nav3: "बँक अधिकारी दृश्य",
    nav4: "मॉडेल तपासणी दृश्य",
    applyTitle: "वैयक्तिक कर्ज अर्ज",
    applySub:
      "खाली नवीन अर्जदाराची माहिती भरा — तुमची पगार स्लिप आणि बँक स्टेटमेंट अपलोड करा किंवा टेस्ट कागदपत्रे तयार करा. सर्व ओळखपत्रे AI पूर्वी मास्क केली जातात.",
    submitBtn: "✨ कर्ज अर्ज सादर करा →",
    lblApplicant: "अर्जदार",
    lblReqLoan: "मागितलेले कर्ज आणि कालावधी",
    lblEstEmi: "अंदाजे मासिक हप्ता (EMI)",
    custSecTitle: "तुमचे मूल्यांकन आणि पुढील पाऊल",
    custSecSub: "सोप्या भाषेत मार्गदर्शन — कोणतेही अंतर्गत बँक स्कोअर नाहीत",
    waysHeading: "💡 पात्रतेचे पर्याय — लगेच लागू करण्यासाठी क्लिक करा",
    chatTitle: "💬 TracePD व्हॉइस आणि चॅट सहाय्यक",
    chatSub: "मराठी, हिन्दी, तमिळ, तेलुगू किंवा इंग्रजीत बोला किंवा टाईप करा",
    autoSpeak: "उत्तरे आपोआप ऐका",
    readAloud: "🔊 मोठ्याने ऐका",
    listenBtn: "🔊 ऐका",
    speakBtn: "🎤 बोला",
    sendBtn: "पाठवा",
    chatPlaceholder: "तुमचे पर्याय किंवा कागदपत्रांबद्दल विचारा...",
    positiveFinding: (amt, m) =>
      `✓ तुमचे पडताळलेले मासिक उत्पन्न ${m} महिन्यांसाठी ${amt} कर्जास सहज पात्र ठरते.`,
    applyWayBtn: (planChar) => `⚡ प्लॅन ${planChar} आता लागू करा`,
    clearEmiBtn: (amt) => `⚡ ${amt}/महिना EMI बंद करून पहा`,
  },
  ta: {
    nav1: "கடன் விண்ணப்பம்",
    nav2: "வாடிக்கையாளர் பக்கம்",
    nav3: "வங்கி அதிகாரி பக்கம்",
    nav4: "மாதிரி சரிபார்ப்பு",
    applyTitle: "தனிநபர் கடன் விண்ணப்பம்",
    applySub:
      "புதிய விண்ணப்பதாரர் விவரங்களை உள்ளிடவும் — சம்பளச் சீட்டு மற்றும் வங்கி அறிக்கையை பதிவேற்றவும். அனைத்து தனிப்பட்ட எண்களும் AI-க்கு முன் மறைக்கப்படும்.",
    submitBtn: "✨ கடன் விண்ணப்பத்தை சமர்ப்பிக்கவும் →",
    lblApplicant: "விண்ணப்பதாரர்",
    lblReqLoan: "கோரிய கடன் & காலம்",
    lblEstEmi: "மதிப்பிடப்பட்ட மாதாந்திர தவணை",
    custSecTitle: "உங்கள் மதிப்பீடு & அடுத்த படிகள்",
    custSecSub: "எளிய மொழியில் வழிகாட்டுதல் — உள் வங்கி மதிப்பெண்கள் இல்லை",
    waysHeading: "💡 முன்னேறும் வழிகள் — உடனே செயல்படுத்த கிளிக் செய்யவும்",
    chatTitle: "💬 TracePD குரல் & அரட்டை உதவியாளர்",
    chatSub: "தமிழ், இந்தி, மராத்தி, தெலுங்கு அல்லது ஆங்கிலத்தில் பேசவும்",
    autoSpeak: "பதில்களை ஒலிக்கச் செய்",
    readAloud: "🔊 ஒலிக்கச் செய்",
    listenBtn: "🔊 கேட்க",
    speakBtn: "🎤 பேசு",
    sendBtn: "அனுப்பு",
    chatPlaceholder: "உங்கள் வழிகள் அல்லது ஆவணங்கள் பற்றி கேளுங்கள்...",
    positiveFinding: (amt, m) =>
      `✓ உங்கள் சரிபார்க்கப்பட்ட மாதாந்திர வருமானம் ${m} மாதங்களுக்கு ${amt} கடனை எளிதாக ஆதரிக்கிறது.`,
    applyWayBtn: (planChar) => `⚡ திட்டம் ${planChar}-ஐ பயன்படுத்து`,
    clearEmiBtn: (amt) => `⚡ ${amt}/மாத EMI முடிப்பதை சோதிக்கவும்`,
  },
  te: {
    nav1: "లోన్ దరఖాస్తు",
    nav2: "కస్టమర్ వ్యూ",
    nav3: "బ్యాంక్ ఆఫీసర్ వ్యూ",
    nav4: "మోడల్ వాలిడేటర్ వ్యూ",
    applyTitle: "పర్సనల్ లోన్ దరఖాస్తు",
    applySub:
      "కొత్త దరఖాస్తుదారు వివరాలను నమోదు చేయండి — పేస్లిప్ మరియు బ్యాంక్ స్టేట్‌మెంట్ అప్‌లోడ్ చేయండి. వ్యక్తిగత గుర్తింపులు AI కంటే ముందే మాస్క్ చేయబడతాయి.",
    submitBtn: "✨ లోన్ దరఖాస్తు సమర్పించండి →",
    lblApplicant: "దరఖాస్తుదారు",
    lblReqLoan: "కోరిన లోన్ & వ్యవధి",
    lblEstEmi: "అంచనా నెలవారీ వాయిదా (EMI)",
    custSecTitle: "మీ అంచనా & తదుపరి చర్యలు",
    custSecSub: "సరళమైన భాషలో మార్గదర్శకత్వం — అంతర్గత బ్యాంక్ స్కోర్లు లేవు",
    waysHeading: "💡 ముందుకు వెళ్లే మార్గాలు — వెంటనే వర్తింపజేయడానికి క్లిక్ చేయండి",
    chatTitle: "💬 TracePD వాయిస్ & చాట్ అసిస్టెంట్",
    chatSub: "తెలుగు, హిందీ, మరాఠీ, తమిళం లేదా ఇంగ్లీషులో మాట్లాడండి లేదా టైప్ చేయండి",
    autoSpeak: "సమాధానాలు వినిపించు",
    readAloud: "🔊 బిగ్గరగా వినండి",
    listenBtn: "🔊 వినండి",
    speakBtn: "🎤 మాట్లాడండి",
    sendBtn: "పంపు",
    chatPlaceholder: "మీ ఎంపికలు లేదా పత్రాల గురించి అడగండి...",
    positiveFinding: (amt, m) =>
      `✓ మీ ధృవీకరించబడిన నెలవారీ ఆదాయం ${m} నెలలకు ${amt} లోన్‌కు సౌకర్యవంతంగా సరిపోతుంది.`,
    applyWayBtn: (planChar) => `⚡ ప్లాన్ ${planChar} ఇప్పుడే వర్తింపజేయి`,
    clearEmiBtn: (amt) => `⚡ ${amt}/నెల EMI మూసివేతను పరీక్షించండి`,
  },
};

function tUI() {
  return UI_I18N[state.language] || UI_I18N.en;
}

function applyUILanguageLabels() {
  const t = tUI();
  const map = {
    "i18n-nav-1": t.nav1,
    "i18n-nav-2": t.nav2,
    "i18n-nav-3": t.nav3,
    "i18n-nav-4": t.nav4,
    "i18n-apply-title": t.applyTitle,
    "i18n-apply-sub": t.applySub,
    "i18n-btn-submit": t.submitBtn,
    "i18n-lbl-applicant": t.lblApplicant,
    "i18n-lbl-reqloan": t.lblReqLoan,
    "i18n-lbl-estemi": t.lblEstEmi,
    "i18n-cust-sec-title": t.custSecTitle,
    "i18n-cust-sec-sub": t.custSecSub,
    "i18n-ways-heading": t.waysHeading,
    "i18n-chat-title": t.chatTitle,
    "i18n-chat-sub": t.chatSub,
    "i18n-autospeak": t.autoSpeak,
    "i18n-btn-send": t.sendBtn,
  };
  for (const [id, text] of Object.entries(map)) {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
  }
  if (!state.activeSpeakBtn) {
    document.getElementById("btn-speak-summary").textContent = t.readAloud;
  }
  document.getElementById("btn-mic-input").textContent = t.speakBtn;
  document.getElementById("chat-input").placeholder = t.chatPlaceholder;
}

const SPEECH_BCP47 = {
  en: "en-IN",
  hi: "hi-IN",
  mr: "mr-IN",
  ta: "ta-IN",
  te: "te-IN",
};

const state = {
  borrowers: [],
  presetMode: "custom", // "custom" | "prime_borrower" | "hidden_obligations" | "insufficient_evidence"
  applicantName: "Vikram Mehta",
  age: 31,
  empTenure: 30,
  salary: 75000,
  declaredEmi: 5000,
  loanAmount: 350000,
  tenure: 36,
  delinq: 0,
  autoDocMode: "clean",
  clearedObligation: 0,
  language: "en",
  liveGeminiReady: false,
  currentData: null, // Official baseline customer application data (never mutated by Officer Sandbox!)
  sandboxData: null, // Temporary Officer-only What-If preview data
  sandboxParams: null, // { loanAmount, tenure, empTenure, delinq, clearedObligation }
  modelCard: null,
  askedQuestions: [],
  activeBankOffer: null, // { title, summary, recommendedLoan, recommendedTenure, clearEmi }
  ledgerFilter: "all",
  activeWoeFeature: "effective_foir",
  tourIndex: 0,
  activeAudio: null,
  activeSpeakBtn: null,
  activeSpeakDefaultLabel: "",
  ttsSeq: 0,
  mediaRecorder: null,
  micStream: null,
  micAudioCtx: null,
  micTimerId: null,
};

const fmtINR = (n) =>
  n == null ? "Unverified" : "₹" + Math.round(Number(n)).toLocaleString("en-IN");

const fmtPct = (n, digits = 1) =>
  n == null ? "N/A" : (Number(n) * 100).toFixed(digits) + "%";

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function calcMonthlyEmi(principal, months, annualRate = 0.135) {
  if (principal <= 0 || months <= 0) return 0;
  const r = annualRate / 12;
  const f = Math.pow(1 + r, months);
  return (principal * r * f) / (f - 1);
}

async function initApp() {
  bindEvents();
  const [health, borrowers, card] = await Promise.all([
    fetch("/health").then((r) => r.json()),
    fetch("/demo/borrowers").then((r) => r.json()),
    fetch("/model-card").then((r) => r.json()),
  ]);

  state.liveGeminiReady = Boolean(health.live_gemini_configured);
  setEngineBadge(state.liveGeminiReady);
  state.borrowers = borrowers;
  state.modelCard = card;

  syncApplyFormUI();
  renderGovernance(card);

  // Open 1st-time Guided Tour immediately
  try {
    if (!localStorage.getItem("tracepd_tour_v3_seen")) {
      openTour(0, false);
    }
  } catch (_) {
    openTour(0, false);
  }

  // Silently initialize baseline state in background so Officer tab has valid data anytime
  await runFreshApplicationSubmit(true);
}

function setEngineBadge(isLive) {
  state.liveGeminiReady = Boolean(isLive);
  document.getElementById("engine-dot").classList.toggle("live", Boolean(isLive));
  document.getElementById("engine-label").textContent = isLive
    ? "Live Gemini Connected"
    : "Offline Engine Ready";
}

function switchScreen(screenId) {
  // Leaving Officer View automatically resets temporary sandbox preview back to customer's original ask
  if (screenId !== "officer" && state.sandboxData) {
    resetOfficerSandboxToOriginal();
  }
  document.querySelectorAll(".journey-step").forEach((b) => {
    b.classList.toggle("active", b.dataset.screen === screenId);
  });
  document.querySelectorAll(".screen").forEach((s) => {
    s.classList.toggle("active", s.id === `screen-${screenId}`);
  });
  if (screenId === "customer") {
    document.getElementById("cust-notif-pill").style.display = "none";
    if (state.currentData) {
      const badge = document.getElementById("chat-unlock-badge");
      badge.textContent = "Ready";
      badge.style.background = "#ecfdf5";
      badge.style.color = "#059669";
      badge.style.borderColor = "#a7f3d0";
    }
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

/* Guided Tour */
function openTour(idx = 0, navigate = true) {
  state.tourIndex = idx;
  const step = TOUR_STEPS[idx];
  document.getElementById("tour-banner").classList.add("open");
  document.getElementById("tour-step-label").textContent = step.stepLabel;
  document.getElementById("tour-title").textContent = step.title;
  document.getElementById("tour-desc").textContent = step.desc;
  document.getElementById("btn-tour-prev").style.display = idx === 0 ? "none" : "inline-flex";
  document.getElementById("btn-tour-next").textContent =
    idx === TOUR_STEPS.length - 1 ? "Finish Tour ✓" : "Next Step →";
  if (navigate) switchScreen(step.screen);
}

function closeTour() {
  document.getElementById("tour-banner").classList.remove("open");
  try {
    localStorage.setItem("tracepd_tour_v3_seen", "1");
  } catch (_) {}
}

/* Voice TTS Read-Aloud (Gemini v1beta neural TTS for all 5 languages + browser fallback) */
async function speakTextAloud(text, btnEl = null) {
  if (!text) return;

  // Toggle stop if clicking the exact button currently playing
  if (btnEl && state.activeSpeakBtn === btnEl) {
    stopAnySpeech();
    return;
  }
  stopAnySpeech();

  const reqId = ++state.ttsSeq;
  if (btnEl) {
    state.activeSpeakBtn = btnEl;
    state.activeSpeakDefaultLabel = btnEl.textContent;
    btnEl.classList.add("speaking");
    btnEl.textContent = "⏳ Generating Voice...";
  }

  try {
    const res = await fetch("/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: state.language }),
    });
    if (reqId !== state.ttsSeq) return;
    if (res.ok) {
      const blob = await res.blob();
      if (reqId !== state.ttsSeq) return;
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      state.activeAudio = audio;
      if (btnEl && state.activeSpeakBtn === btnEl) {
        btnEl.textContent = "⏹ Stop Audio";
      }
      audio.onended = () => stopAnySpeech();
      audio.onerror = () => stopAnySpeech();
      await audio.play();
      return;
    }
  } catch (_) {
    if (reqId !== state.ttsSeq) return;
  }

  if ("speechSynthesis" in window) {
    const utter = new SpeechSynthesisUtterance(text);
    const targetLang = SPEECH_BCP47[state.language] || "en-IN";
    utter.lang = targetLang;
    const voices = window.speechSynthesis.getVoices();
    const matched = voices.find((v) => v.lang.toLowerCase().startsWith(state.language));
    if (matched) {
      utter.voice = matched;
    }
    if (btnEl && state.activeSpeakBtn === btnEl) {
      btnEl.textContent = "⏹ Stop Audio";
    }
    utter.onend = () => stopAnySpeech();
    utter.onerror = () => stopAnySpeech();
    window.speechSynthesis.speak(utter);
  } else {
    stopAnySpeech();
  }
}

function stopAnySpeech() {
  state.ttsSeq += 1;
  if (state.activeAudio) {
    state.activeAudio.pause();
    state.activeAudio = null;
  }
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  if (state.activeSpeakBtn) {
    state.activeSpeakBtn.classList.remove("speaking");
    state.activeSpeakBtn.textContent = state.activeSpeakDefaultLabel || "🔊 Listen";
    state.activeSpeakBtn = null;
  }
}

/* Multilingual Voice Microphone Input:
   Uses MediaRecorder + Gemini Multimodal STT (`/api/stt`) so Hindi, Marathi,
   Tamil, Telugu, Hinglish, and English all transcribe accurately without OS language packs! */
async function startVoiceMicInput() {
  const micBtn = document.getElementById("btn-mic-input");
  const chatInp = document.getElementById("chat-input");

  // If already recording, clicking again stops & submits immediately!
  if (state.mediaRecorder && state.mediaRecorder.state === "recording") {
    stopActiveMicRecording();
    return;
  }

  stopAnySpeech();

  // Prefer MediaRecorder -> Gemini `/api/stt` whenever live Gemini is connected
  if (state.liveGeminiReady && navigator.mediaDevices && window.MediaRecorder) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      state.micStream = stream;

      const preferredTypes = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/mp4",
        "audio/ogg",
      ];
      const supportedMime =
        preferredTypes.find((t) => MediaRecorder.isTypeSupported(t)) || "";
      const recorder = supportedMime
        ? new MediaRecorder(stream, { mimeType: supportedMime })
        : new MediaRecorder(stream);
      state.mediaRecorder = recorder;

      const chunks = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data && ev.data.size > 0) chunks.push(ev.data);
      };

      recorder.onstop = async () => {
        cleanupMicResources();
        if (!chunks.length) return;
        const baseMime = (recorder.mimeType || "audio/webm").split(";")[0];
        const ext = baseMime.includes("mp4") ? "m4a" : "webm";
        const blob = new Blob(chunks, { type: baseMime });
        if (blob.size < 400) return;

        const prevPlaceholder = chatInp.placeholder;
        chatInp.placeholder = "⏳ Transcribing your voice...";
        micBtn.disabled = true;
        micBtn.textContent = "⏳...";

        try {
          const fd = new FormData();
          fd.append("audio_file", blob, `voice.${ext}`);
          fd.append("language", state.language);
          const res = await fetch("/api/stt", { method: "POST", body: fd });
          if (res.ok) {
            const out = await res.json();
            const text = (out.transcript || "").trim();
            if (text) {
              chatInp.value = "";
              await askCustomerAssistant(text);
            } else {
              chatInp.placeholder = "Didn't catch that — tap 🎤 and speak clearly...";
              setTimeout(() => {
                chatInp.placeholder = tUI().chatPlaceholder;
              }, 2500);
            }
          }
        } finally {
          micBtn.disabled = false;
          micBtn.textContent = tUI().speakBtn;
          chatInp.placeholder = prevPlaceholder;
        }
      };

      recorder.start();
      micBtn.classList.add("recording");
      micBtn.textContent = "⏹ Stop";

      // Automatic silence detection: auto-stop after speech followed by ~1.4s pause (or 12s max)
      setupAutoSilenceStop(stream, 12000);
      return;
    } catch (_) {
      cleanupMicResources();
      // Fall through to browser SpeechRecognition if mic permission / MediaRecorder unavailable
    }
  }

  // Fallback for offline English browser speech recognition
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    alert(
      "Connect your Gemini API key (top right) to enable multilingual voice recognition in Hindi, Marathi, Tamil, Telugu, and English!"
    );
    return;
  }
  const rec = new SR();
  rec.lang = SPEECH_BCP47[state.language] || "en-IN";
  rec.interimResults = false;
  micBtn.classList.add("recording");
  micBtn.textContent = "🔴...";

  rec.onresult = (ev) => {
    const transcript = ev.results?.[0]?.[0]?.transcript || "";
    if (transcript.trim()) {
      askCustomerAssistant(transcript.trim());
    }
  };
  rec.onerror = () => {
    micBtn.classList.remove("recording");
    micBtn.textContent = tUI().speakBtn;
  };
  rec.onend = () => {
    micBtn.classList.remove("recording");
    micBtn.textContent = tUI().speakBtn;
  };
  rec.start();
}

function setupAutoSilenceStop(stream, maxDurationMs = 12000) {
  const startTs = performance.now();
  let heardSpeech = false;
  let silentSince = null;

  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (AudioCtx) {
      const ctx = new AudioCtx();
      state.micAudioCtx = ctx;
      const src = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 512;
      src.connect(analyser);
      const buf = new Uint8Array(analyser.fftSize);

      state.micTimerId = setInterval(() => {
        const elapsed = performance.now() - startTs;
        if (elapsed >= maxDurationMs) {
          stopActiveMicRecording();
          return;
        }
        analyser.getByteTimeDomainData(buf);
        let sumSq = 0;
        for (let i = 0; i < buf.length; i++) {
          const norm = (buf[i] - 128) / 128;
          sumSq += norm * norm;
        }
        const rms = Math.sqrt(sumSq / buf.length);
        if (rms > 0.025) {
          heardSpeech = true;
          silentSince = null;
        } else if (heardSpeech) {
          if (!silentSince) silentSince = performance.now();
          else if (performance.now() - silentSince > 1400) {
            stopActiveMicRecording();
          }
        }
      }, 120);
      return;
    }
  } catch (_) {}

  state.micTimerId = setTimeout(() => stopActiveMicRecording(), maxDurationMs);
}

function stopActiveMicRecording() {
  if (state.mediaRecorder && state.mediaRecorder.state === "recording") {
    state.mediaRecorder.stop();
  } else {
    cleanupMicResources();
  }
}

function cleanupMicResources() {
  if (state.micTimerId) {
    clearInterval(state.micTimerId);
    clearTimeout(state.micTimerId);
    state.micTimerId = null;
  }
  if (state.micAudioCtx) {
    state.micAudioCtx.close().catch(() => {});
    state.micAudioCtx = null;
  }
  if (state.micStream) {
    state.micStream.getTracks().forEach((t) => t.stop());
    state.micStream = null;
  }
  state.mediaRecorder = null;
  const micBtn = document.getElementById("btn-mic-input");
  if (micBtn) {
    micBtn.classList.remove("recording");
    micBtn.textContent = tUI().speakBtn;
  }
}

/* Screen 1: Fresh Loan Application Form & Presets */
function applyPresetSelection(presetKey) {
  state.presetMode = presetKey;
  state.clearedObligation = 0;
  state.activeBankOffer = null;
  document.querySelectorAll(".preset-chip").forEach((c) => {
    c.classList.toggle("active", c.dataset.preset === presetKey);
  });

  if (presetKey === "custom") {
    state.applicantName = "Vikram Mehta";
    state.age = 31;
    state.empTenure = 30;
    state.salary = 75000;
    state.declaredEmi = 5000;
    state.loanAmount = 350000;
    state.tenure = 36;
    state.delinq = 0;
    state.autoDocMode = "clean";
  } else {
    const found = state.borrowers.find((b) => b.archetype === presetKey);
    if (found && found.defaults) {
      const d = found.defaults;
      state.applicantName = found.applicant_label;
      state.age = d.age_years;
      state.empTenure = d.employment_tenure_months;
      state.salary = d.declared_monthly_net_income_inr;
      state.declaredEmi = d.declared_existing_emi_inr;
      state.loanAmount = d.requested_loan_amount_inr;
      state.tenure = d.requested_tenure_months;
      state.delinq = d.prior_delinquencies_12m;
      state.autoDocMode =
        presetKey === "hidden_obligations"
          ? "hidden_emi"
          : presetKey === "insufficient_evidence"
            ? "blurry_docs"
            : "clean";
    }
  }
  syncApplyFormUI();
}

function syncApplyFormUI() {
  document.getElementById("app-name").value = state.applicantName;
  document.getElementById("app-age").value = state.age;
  document.getElementById("app-emp").value = state.empTenure;
  document.getElementById("app-salary").value = state.salary;
  document.getElementById("app-emi").value = state.declaredEmi;
  document.getElementById("app-delinq").value = String(state.delinq);
  document.getElementById("app-loan-num").value = state.loanAmount;
  document.getElementById("app-loan-slider").value = Math.min(state.loanAmount, 1200000);
  document.getElementById("app-lbl-tenure").textContent = `${state.tenure} months`;
  document.getElementById("app-auto-doc-mode").value = state.autoDocMode;

  const estEmi = calcMonthlyEmi(state.loanAmount, state.tenure);
  document.getElementById("app-est-emi").textContent = `${fmtINR(estEmi)}/mo`;

  document.querySelectorAll("#apply-tenure-pills .seg-pill").forEach((p) => {
    p.classList.toggle("active", Number(p.dataset.t) === Number(state.tenure));
  });

  // Sync Officer sandbox controls from active sandbox (if testing) or baseline customer ask
  const sbLoan = state.sandboxParams ? state.sandboxParams.loanAmount : state.loanAmount;
  const sbTen = state.sandboxParams ? state.sandboxParams.tenure : state.tenure;
  const sbEmp = state.sandboxParams ? state.sandboxParams.empTenure : state.empTenure;
  const sbDel = state.sandboxParams ? state.sandboxParams.delinq : state.delinq;

  document.getElementById("off-inp-loan").value = Math.min(sbLoan, 1200000);
  document.getElementById("off-lbl-loan").textContent = fmtINR(sbLoan);
  document.getElementById("off-inp-tenure").value = String(sbTen);
  document.getElementById("off-inp-emp").value = sbEmp;
  document.getElementById("off-lbl-emp").textContent = `${sbEmp}m`;
  document.getElementById("off-inp-delinq").value = String(sbDel);
  document.getElementById("btn-off-reset").style.display = state.sandboxData
    ? "inline-flex"
    : "none";
}

function readFormIntoState() {
  state.applicantName = document.getElementById("app-name").value.trim() || "New Applicant";
  state.age = Number(document.getElementById("app-age").value) || 31;
  state.empTenure = Number(document.getElementById("app-emp").value) || 24;
  state.salary = Number(document.getElementById("app-salary").value) || 60000;
  state.declaredEmi = Number(document.getElementById("app-emi").value) || 0;
  state.loanAmount = Number(document.getElementById("app-loan-num").value) || 300000;
  state.delinq = Number(document.getElementById("app-delinq").value) || 0;
  state.autoDocMode = document.getElementById("app-auto-doc-mode").value;
}

async function runFreshApplicationSubmit(silentBackground = false) {
  if (!silentBackground) {
    readFormIntoState();
  }
  state.askedQuestions = [];
  state.activeBankOffer = null;
  state.clearedObligation = 0;

  const formEl = document.getElementById("fresh-loan-form");
  const procEl = document.getElementById("apply-processing");
  const stepsEl = document.getElementById("processing-steps");

  if (!silentBackground) {
    formEl.style.display = "none";
    procEl.style.display = "block";
    stepsEl.innerHTML = "";
  }

  const fd = new FormData();
  fd.append("applicant_name", state.applicantName);
  fd.append("age_years", String(state.age));
  fd.append("employment_tenure_months", String(state.empTenure));
  fd.append("declared_monthly_net_income_inr", String(state.salary));
  fd.append("declared_existing_emi_inr", String(state.declaredEmi));
  fd.append("requested_loan_amount_inr", String(state.loanAmount));
  fd.append("requested_tenure_months", String(state.tenure));
  fd.append("prior_delinquencies_12m", String(state.delinq));
  fd.append("auto_doc_mode", state.autoDocMode);
  fd.append("preset_archetype", state.presetMode === "custom" ? "" : state.presetMode);
  fd.append("language", state.language);

  const psFile = document.getElementById("app-file-payslip").files[0];
  const feedFile = document.getElementById("app-file-feed").files[0];
  if (psFile) fd.append("payslip_file", psFile);
  if (feedFile) fd.append("bank_feed_file", feedFile);

  const reqPromise = fetch("/api/apply/fresh", { method: "POST", body: fd }).then((r) => {
    if (!r.ok) throw new Error("Failed to submit application");
    return r.json();
  });

  if (!silentBackground) {
    const stages = [
      "🔒 Scrubbing PAN, Aadhaar, Account # & Contact IDs before AI...",
      "📄 Reading Payslip & Bank Statement recurring cash-flow obligations...",
      "📈 Computing calibrated 12m Statistical PD (WOE Logistic Regression)...",
      "🧭 Preparing plain-language Customer Portal & Voice Co-Pilot...",
    ];
    for (const s of stages) {
      stepsEl.insertAdjacentHTML("beforeend", `<div>✓ ${escapeHtml(s)}</div>`);
      await new Promise((r) => setTimeout(r, 150));
    }
  }

  const data = await reqPromise;
  state.currentData = data;
  state.sandboxData = null;
  state.sandboxParams = null;
  setEngineBadge(data.engine_mode === "live_gemini");
  syncApplyFormUI();
  renderCustomerScreen(data);
  renderOfficerScreen(data);

  if (!silentBackground) {
    const badge = document.getElementById("chat-unlock-badge");
    badge.textContent = "Ready";
    badge.style.background = "#ecfdf5";
    badge.style.color = "#059669";
    badge.style.borderColor = "#a7f3d0";

    procEl.style.display = "none";
    formEl.style.display = "grid";
    document.getElementById("off-quick-borrower").value = "current";
    switchScreen("customer");
  }
}

/* Re-score official baseline application (used when Customer accepts offer or language changes) */
async function rescoreActiveApplication() {
  state.sandboxData = null;
  state.sandboxParams = null;
  const data = await _fetchAssessmentForParams({
    loanAmount: state.loanAmount,
    tenure: state.tenure,
    empTenure: state.empTenure,
    delinq: state.delinq,
    clearedObligation: state.clearedObligation,
  });
  state.currentData = data;
  syncApplyFormUI();
  renderCustomerScreen(data);
  renderOfficerScreen(data);
}

/* Officer-ONLY What-If Sandbox Simulation (NEVER mutates Customer View or original ask!) */
async function runOfficerSandboxPreview(customParams) {
  state.sandboxParams = { ...customParams };
  const preview = await _fetchAssessmentForParams(state.sandboxParams);
  state.sandboxData = preview;
  syncApplyFormUI();
  renderOfficerScreen(preview);
}

function resetOfficerSandboxToOriginal() {
  state.sandboxData = null;
  state.sandboxParams = null;
  syncApplyFormUI();
  if (state.currentData) {
    renderOfficerScreen(state.currentData);
  }
}

async function _fetchAssessmentForParams(params) {
  if (state.presetMode !== "custom") {
    const res = await fetch("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        archetype: state.presetMode,
        requested_loan_amount_inr: params.loanAmount,
        requested_tenure_months: params.tenure,
        declared_existing_emi_inr: state.declaredEmi,
        age_years: state.age,
        employment_tenure_months: params.empTenure,
        prior_delinquencies_12m: params.delinq,
        cleared_obligation_amount_inr: params.clearedObligation,
        language: state.language,
        prefer_live_gemini: true,
      }),
    });
    const data = await res.json();
    data.applicant_display_label = state.applicantName;
    return data;
  }

  const fd = new FormData();
  fd.append("applicant_name", state.applicantName);
  fd.append("age_years", String(state.age));
  fd.append("employment_tenure_months", String(params.empTenure));
  fd.append("declared_monthly_net_income_inr", String(state.salary));
  fd.append("declared_existing_emi_inr", String(state.declaredEmi));
  fd.append("requested_loan_amount_inr", String(params.loanAmount));
  fd.append("requested_tenure_months", String(params.tenure));
  fd.append("prior_delinquencies_12m", String(params.delinq));
  fd.append("auto_doc_mode", state.autoDocMode);
  fd.append("cleared_obligation_amount_inr", String(params.clearedObligation));
  fd.append("language", state.language);
  const res = await fetch("/api/apply/fresh", { method: "POST", body: fd });
  return await res.json();
}

/* Screen 2: Customer Portal, Plan-A Offer Card, Re-Upload & Non-Looping Chat */
function renderCustomerScreen(data) {
  const cv = data.customer_view;
  const outcome = data.officer_view.outcome;
  const banner = document.getElementById("cust-banner");
  const pill = document.getElementById("cust-app-pill");

  banner.className = "status-banner";
  if (outcome === "PASS_TO_POLICY_APPROVAL") {
    banner.classList.add("approve");
    pill.className = "badge badge-emerald";
    pill.textContent = `✓ Pre-Verified · ${cv.application_id}`;
  } else if (outcome === "DECLINE_WITH_PATH") {
    banner.classList.add("decline");
    pill.className = "badge badge-amber";
    pill.textContent = `Ways Forward Ready · ${cv.application_id}`;
  } else {
    banner.classList.add("review");
    pill.className = "badge badge-blue";
    pill.textContent = `Document Check Needed · ${cv.application_id}`;
  }

  document.getElementById("cust-headline").textContent = cv.status_headline;
  document.getElementById("cust-summary").textContent = cv.plain_language_summary;
  document.getElementById("cust-disclaimer").textContent = cv.disclaimer;
  document.getElementById("cust-json-proof").textContent = JSON.stringify(cv, null, 2);

  // Customer's own request strip
  document.getElementById("cust-strip-name").textContent =
    `${data.applicant_display_label || state.applicantName} (${cv.application_id})`;
  document.getElementById("cust-strip-loan").textContent =
    `${fmtINR(data.application.requested_loan_amount_inr)} · ${data.application.requested_tenure_months} Months`;
  document.getElementById("cust-strip-emi").textContent =
    `${fmtINR(calcMonthlyEmi(data.application.requested_loan_amount_inr, data.application.requested_tenure_months))}/mo`;

  // Auto-show inline Document Re-Upload panel ONLY when document quality/history gates triggered
  const docCodes = ["RC_DOC_UNREADABLE", "RC_THIN_BANK_HISTORY", "RC_INCOME_MISMATCH"];
  const needsDocReupload = (data.officer_view.decision_details.reason_codes || []).some((c) =>
    docCodes.includes(c)
  );
  const reupPanel = document.getElementById("cust-reupload-panel");
  reupPanel.classList.toggle("show", needsDocReupload);

  // Render Officer-Dispatched Plan A Offer Spotlight if present
  const offerCard = document.getElementById("cust-bank-offer-card");
  if (state.activeBankOffer) {
    offerCard.classList.add("show");
    document.getElementById("cust-offer-title").textContent = state.activeBankOffer.title;
    document.getElementById("cust-offer-body").textContent = state.activeBankOffer.summary;
  } else {
    offerCard.classList.remove("show");
  }

  // Plain-language findings
  const findingsEl = document.getElementById("cust-findings-list");
  if (cv.customer_reasons && cv.customer_reasons.length) {
    findingsEl.innerHTML = cv.customer_reasons
      .map(
        (r) =>
          `<div style="padding:12px 14px; border-radius:10px; background:var(--bg-subtle); border:1px solid var(--border); font-size:13.5px;">• ${escapeHtml(r)}</div>`
      )
      .join("");
  } else {
    const posMsg = tUI().positiveFinding(
      fmtINR(data.application.requested_loan_amount_inr),
      data.application.requested_tenure_months
    );
    findingsEl.innerHTML = `<div style="padding:12px 14px; border-radius:10px; background:var(--emerald-soft); border:1px solid var(--emerald-border); color:var(--emerald); font-size:13.5px; font-weight:600;">${escapeHtml(posMsg)}</div>`;
  }

  // Ways Forward Cards
  const waysWrap = document.getElementById("cust-ways-wrap");
  const waysCards = document.getElementById("cust-ways-cards");
  if (cv.ways_forward && cv.ways_forward.length) {
    waysWrap.style.display = "flex";
    waysCards.innerHTML = renderWayCardsHtml(cv.ways_forward, false);
    bindWayButtons(waysCards, cv.ways_forward);
  } else {
    waysWrap.style.display = "none";
  }

  // Reset welcome bubble in selected language & render fresh stage-matched suggested chips
  const chatFeed = document.getElementById("chat-feed");
  const greetFn = WELCOME_PREFIX[state.language] || WELCOME_PREFIX.en;
  const welcomeMsg = `${greetFn(data.applicant_display_label || "Applicant")} ${cv.plain_language_summary}`;
  chatFeed.innerHTML = buildBotBubbleHtml(welcomeMsg);
  bindBubbleSpeakButtons(chatFeed);

  renderDynamicChips(data.initial_suggested_questions || []);
}

function buildBotBubbleHtml(text) {
  return `
    <div class="bubble bot">
      <div>${escapeHtml(text)}</div>
      <div style="margin-top:6px; display:flex; justify-content:flex-end;">
        <button type="button" class="voice-btn btn-bubble-speak" data-speech="${escapeHtml(text)}" style="font-size:11px; padding:2px 8px;">${escapeHtml(tUI().listenBtn)}</button>
      </div>
    </div>
  `;
}

function bindBubbleSpeakButtons(container) {
  container.querySelectorAll(".btn-bubble-speak").forEach((btn) => {
    if (btn.dataset.bound) return;
    btn.dataset.bound = "1";
    btn.addEventListener("click", () => speakTextAloud(btn.dataset.speech, btn));
  });
}

function renderDynamicChips(questions) {
  const wrap = document.getElementById("dynamic-chat-chips");
  if (!questions || questions.length === 0) {
    wrap.innerHTML = `<span style="font-size:11.5px; color:var(--text-muted); padding:2px 4px;">✓ Suggested topics covered — type or 🎤 speak any question below!</span>`;
    return;
  }
  wrap.innerHTML = questions
    .map(
      (q) =>
        `<button type="button" class="prompt-chip" data-q="${escapeHtml(q)}">${escapeHtml(q)}</button>`
    )
    .join("");
  wrap.querySelectorAll(".prompt-chip").forEach((chip) => {
    chip.addEventListener("click", () => askCustomerAssistant(chip.dataset.q));
  });
}

async function askCustomerAssistant(question) {
  if (!state.currentData || !question.trim()) return;
  const cleanQ = question.trim();
  const feed = document.getElementById("chat-feed");
  feed.insertAdjacentHTML("beforeend", `<div class="bubble user">${escapeHtml(cleanQ)}</div>`);
  feed.scrollTop = feed.scrollHeight;

  const offerNote = state.activeBankOffer ? state.activeBankOffer.summary : null;
  const res = await fetch("/customer/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      customer_view: state.currentData.customer_view,
      question: cleanQ,
      asked_questions: state.askedQuestions,
      language: state.language,
      customer_offer_note: offerNote,
      prefer_live_gemini: true,
    }),
  });
  const out = await res.json();
  state.askedQuestions.push(cleanQ);

  feed.insertAdjacentHTML("beforeend", buildBotBubbleHtml(out.reply));
  bindBubbleSpeakButtons(feed);
  feed.scrollTop = feed.scrollHeight;

  // Update chips with non-repeating follow-ups!
  renderDynamicChips(out.suggested_questions || []);

  if (document.getElementById("chk-auto-speak").checked) {
    speakTextAloud(out.reply);
  }
}

/* Customer Document Re-Upload Handler */
async function submitCustomerReupload(simulateClear = false) {
  if (!state.currentData) return;
  const fb = document.getElementById("reup-feedback");
  fb.style.color = "var(--blue)";
  fb.textContent = "Verifying newly uploaded documents...";

  const fd = new FormData();
  fd.append("application_json", JSON.stringify(state.currentData.application));
  fd.append("applicant_name", state.applicantName);
  fd.append("language", state.language);
  fd.append("simulate_clear_docs", simulateClear ? "true" : "false");

  const psFile = document.getElementById("reup-payslip").files[0];
  const feedFile = document.getElementById("reup-feed").files[0];
  if (psFile) fd.append("payslip_file", psFile);
  if (feedFile) fd.append("bank_feed_file", feedFile);

  const res = await fetch("/api/customer/reupload", { method: "POST", body: fd });
  if (!res.ok) {
    const err = await res.json();
    fb.style.color = "var(--rose)";
    fb.textContent = err.detail || "Please select a file to upload.";
    return;
  }
  const updated = await res.json();
  state.currentData = updated;
  state.sandboxData = null;
  state.sandboxParams = null;
  state.autoDocMode = "clean";
  state.askedQuestions = [];
  fb.textContent = "";
  renderCustomerScreen(updated);
  renderOfficerScreen(updated);

  const feed = document.getElementById("chat-feed");
  feed.insertAdjacentHTML(
    "beforeend",
    buildBotBubbleHtml(
      "Thank you! Your updated documents were verified clearly and your assessment has been refreshed above."
    )
  );
  bindBubbleSpeakButtons(feed);
}

function _validateSafeOfficerNote(note) {
  if (!note) return { ok: true, clean: "" };
  const forbidden = /\b(pd|probability\s+of\s+default|woe|cutoff|log[\s_-]*odds|rc_[a-z_]+|100%\s*guarantee)\b/i;
  if (forbidden.test(note)) {
    return {
      ok: false,
      reason:
        "🛡️ Guardrail Blocked: Officer notes to customers cannot include internal PD scores, WOE values, policy reason codes, or approval guarantees.",
    };
  }
  const piiMasked = note
    .replace(/\b[A-Za-z]{5}[0-9]{4}[A-Za-z]\b/g, "[MASKED_PAN]")
    .replace(/\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b/g, "[MASKED_AADHAAR]")
    .replace(/\b[6-9]\d{9}\b/g, "[MASKED_PHONE]");
  return { ok: true, clean: piiMasked };
}

/* Officer -> Customer Two-Way Dispatch (Plan A Offer / Doc Request) */
function dispatchPlanAToCustomer() {
  if (!state.currentData) return;
  const rawNote = document.getElementById("off-custom-note").value.trim();
  const fb = document.getElementById("off-dispatch-feedback");

  const check = _validateSafeOfficerNote(rawNote);
  if (!check.ok) {
    fb.style.color = "var(--rose)";
    fb.textContent = check.reason;
    return;
  }
  fb.style.color = "var(--emerald)";
  const customNote = check.clean;

  // If Officer tested custom terms in What-If Sandbox, send THOSE exact sandbox terms as Plan A
  // AND automatically reset the Officer screen back to the Customer's Original Request!
  if (state.sandboxData && state.sandboxParams) {
    const sp = state.sandboxParams;
    const clearPart =
      sp.clearedObligation > 0
        ? ` and closing one existing ${fmtINR(sp.clearedObligation)}/month obligation`
        : "";
    const summaryText =
      `Credit Officer Plan A Proposal: ${fmtINR(sp.loanAmount)} over ${sp.tenure} months${clearPart}.` +
      (customNote ? ` Credit Team Note: ${customNote}` : "");
    state.activeBankOffer = {
      title: "Plan A — Personalized Offer From Credit Officer",
      summary: summaryText,
      recommendedLoan: sp.loanAmount,
      recommendedTenure: sp.tenure,
      clearEmi: sp.clearedObligation > 0 ? sp.clearedObligation : null,
    };
    resetOfficerSandboxToOriginal();
  } else {
    const dec = state.currentData.officer_view.decision_details;
    if (dec.paths_forward && dec.paths_forward.length > 0) {
      const topPath = dec.paths_forward[0];
      const summaryText =
        topPath.action_summary + (customNote ? ` Credit Team Note: ${customNote}` : "");
      state.activeBankOffer = {
        title: "Plan A — Pre-Checked Alternative Loan Offer",
        summary: summaryText,
        recommendedLoan: topPath.recommended_loan_amount_inr,
        recommendedTenure: topPath.recommended_tenure_months,
        clearEmi: topPath.obligation_to_clear_inr,
      };
    } else {
      state.activeBankOffer = {
        title: "Credit Team Pre-Sanction Update",
        summary:
          customNote ||
          `Good news! Your request for ${fmtINR(state.currentData.application.requested_loan_amount_inr)} over ${state.currentData.application.requested_tenure_months} months meets cash-flow eligibility.`,
        recommendedLoan: state.currentData.application.requested_loan_amount_inr,
        recommendedTenure: state.currentData.application.requested_tenure_months,
        clearEmi: null,
      };
    }
  }

  renderCustomerScreen(state.currentData);
  const notif = document.getElementById("cust-notif-pill");
  notif.textContent = "Plan A!";
  notif.style.display = "inline-block";
  fb.textContent =
    "✓ Sent Plan A Offer to Customer View (Officer view restored to Customer's Original Ask until Customer accepts)!";
}

function dispatchDocRequestToCustomer() {
  if (!state.currentData) return;
  const rawNote = document.getElementById("off-custom-note").value.trim();
  const fb = document.getElementById("off-dispatch-feedback");
  const check = _validateSafeOfficerNote(rawNote);
  if (!check.ok) {
    fb.style.color = "var(--rose)";
    fb.textContent = check.reason;
    return;
  }
  fb.style.color = "var(--emerald)";
  const customNote = check.clean;
  document.getElementById("cust-reupload-panel").classList.add("show");

  const feed = document.getElementById("chat-feed");
  const msg =
    customNote ||
    "Credit Specialist Update: Please upload a clearer payslip (PDF/PNG) and 3-month bank statement using the yellow 'Upload Clearer Documents' box above.";
  feed.insertAdjacentHTML("beforeend", buildBotBubbleHtml(msg));
  bindBubbleSpeakButtons(feed);

  const notif = document.getElementById("cust-notif-pill");
  notif.textContent = "Docs Requested";
  notif.style.display = "inline-block";
  document.getElementById("off-dispatch-feedback").textContent =
    "✓ Document re-upload request sent to Customer Portal & Chat!";
}

async function acceptBankOfferAsCustomer() {
  if (!state.activeBankOffer) return;
  const offer = state.activeBankOffer;
  if (offer.clearEmi) {
    state.clearedObligation = offer.clearEmi;
  }
  if (offer.recommendedLoan) {
    state.loanAmount = offer.recommendedLoan;
  }
  if (offer.recommendedTenure) {
    state.tenure = offer.recommendedTenure;
  }
  state.activeBankOffer = null;
  syncApplyFormUI();
  await rescoreActiveApplication();

  const feed = document.getElementById("chat-feed");
  feed.insertAdjacentHTML(
    "beforeend",
    buildBotBubbleHtml(
      `✓ You accepted Plan A (${fmtINR(state.loanAmount)} over ${state.tenure} months). Your updated status is shown above!`
    )
  );
  bindBubbleSpeakButtons(feed);
}

/* Shared Way-Forward Card Renderer */
function renderWayCardsHtml(paths, includeFoir) {
  const ui = includeFoir ? UI_I18N.en : tUI();
  return paths
    .map((p, idx) => {
      const foirLine =
        includeFoir && p.resulting_foir != null
          ? `<div style="font-size:12px; color:var(--text-muted);">Resulting FOIR: <strong>${(p.resulting_foir * 100).toFixed(1)}%</strong> (≤ 50% cap)</div>`
          : "";
      const planChar = String.fromCharCode(65 + idx);
      const btnText = p.obligation_to_clear_inr
        ? ui.clearEmiBtn(fmtINR(p.obligation_to_clear_inr))
        : ui.applyWayBtn(planChar);
      return `
        <div class="way-card">
          <div style="font-size:11.5px; font-weight:700; text-transform:uppercase; color:var(--emerald);">Plan ${planChar}</div>
          <div style="font-size:13.5px; color:var(--text-main); font-weight:500;">${escapeHtml(p.action_summary)}</div>
          ${foirLine}
          <div>
            <button type="button" class="btn btn-primary btn-apply-way" data-idx="${idx}" style="font-size:12.5px; padding:6px 12px;">${escapeHtml(btnText)}</button>
          </div>
        </div>
      `;
    })
    .join("");
}

function bindWayButtons(container, paths, isOfficerScope = false) {
  container.querySelectorAll(".btn-apply-way").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const p = paths[Number(btn.dataset.idx)];
      if (!p) return;
      if (isOfficerScope) {
        // Inside Bank Officer View: preview in Officer Sandbox ONLY without touching Customer's original request!
        await runOfficerSandboxPreview({
          loanAmount: p.recommended_loan_amount_inr || state.loanAmount,
          tenure: p.recommended_tenure_months || state.tenure,
          empTenure: state.empTenure,
          delinq: state.delinq,
          clearedObligation: p.obligation_to_clear_inr || 0,
        });
      } else {
        // Inside Customer View: Customer chose to apply this option to their own request
        if (p.obligation_to_clear_inr) {
          state.clearedObligation = p.obligation_to_clear_inr;
        } else {
          if (p.recommended_loan_amount_inr) state.loanAmount = p.recommended_loan_amount_inr;
          if (p.recommended_tenure_months) state.tenure = p.recommended_tenure_months;
        }
        syncApplyFormUI();
        await rescoreActiveApplication();
      }
    });
  });
}

/* Screen 3: Clean Bank Officer View */
function renderOfficerScreen(data) {
  const ov = data.officer_view;
  const dec = ov.decision_details;
  const rep = ov.evidence_report;
  const orig = state.currentData || data;
  const origDec = orig.officer_view.decision_details;
  const isSandbox = Boolean(state.sandboxData && data === state.sandboxData);

  document.getElementById("off-title").textContent =
    `Underwriting Review · ${orig.officer_view.application_id}` +
    (isSandbox ? " (Sandbox Preview)" : "");

  // Always keep Customer's Original Submitted Ask visible at the top!
  const origPdTxt = orig.officer_view.statistical_pd
    ? `${(orig.officer_view.statistical_pd.calibrated_pd * 100).toFixed(2)}% PD`
    : "Unscored PD";
  document.getElementById("off-orig-ask-line").textContent =
    `📌 Customer's Original Ask: ${fmtINR(orig.application.requested_loan_amount_inr)} over ${orig.application.requested_tenure_months}m · Original FOIR ${fmtPct(origDec.post_loan_foir)} · ${origPdTxt}`;

  document.getElementById("off-req-meta").textContent = isSandbox
    ? `🧪 Currently Previewing Sandbox: ${fmtINR(data.application.requested_loan_amount_inr)} over ${data.application.requested_tenure_months}m · Sandbox EMI ${fmtINR(dec.proposed_emi_inr)}/mo`
    : `Proposed EMI ${fmtINR(dec.proposed_emi_inr)}/mo · Policy v${dec.policy_version}`;

  const sbBanner = document.getElementById("off-sandbox-banner");
  if (isSandbox) {
    sbBanner.style.display = "flex";
    const newPdTxt = ov.statistical_pd
      ? `${(ov.statistical_pd.calibrated_pd * 100).toFixed(2)}% PD`
      : "Unscored";
    document.getElementById("off-sandbox-compare-text").innerHTML =
      `<strong>Original Ask:</strong> ${fmtINR(orig.application.requested_loan_amount_inr)} (${orig.application.requested_tenure_months}m · FOIR ${fmtPct(origDec.post_loan_foir)} · ${origPdTxt}) &nbsp;➔&nbsp; ` +
      `<strong>Sandbox Test:</strong> ${fmtINR(data.application.requested_loan_amount_inr)} (${data.application.requested_tenure_months}m · FOIR ${fmtPct(dec.post_loan_foir)} · ${newPdTxt})`;
  } else {
    sbBanner.style.display = "none";
  }
  document.getElementById("btn-off-reset").style.display = isSandbox ? "inline-flex" : "none";
  document.getElementById("off-dispatch-feedback").textContent = "";

  const outBadge = document.getElementById("off-outcome-badge");
  if (ov.outcome === "PASS_TO_POLICY_APPROVAL") {
    outBadge.className = "badge badge-emerald";
    outBadge.textContent = "PASS TO POLICY APPROVAL";
  } else if (ov.outcome === "DECLINE_WITH_PATH") {
    outBadge.className = "badge badge-rose";
    outBadge.textContent = "DECLINE — PLAN A COUNTER-OFFER READY";
  } else {
    outBadge.className = "badge badge-blue";
    outBadge.textContent = "MANUAL REVIEW (NO GUESSED PD)";
  }

  const pdNum = document.getElementById("off-pd-num");
  const pdFoot = document.getElementById("off-pd-foot");
  if (ov.statistical_pd) {
    const pd = ov.statistical_pd.calibrated_pd;
    pdNum.textContent = (pd * 100).toFixed(2) + "%";
    pdNum.style.color =
      ov.statistical_pd.risk_band === "LOW"
        ? "var(--emerald)"
        : ov.statistical_pd.risk_band === "MEDIUM"
          ? "var(--amber)"
          : "var(--rose)";
    pdFoot.textContent = `${ov.statistical_pd.risk_band} Risk Band · ${lookupDecileText(pd)}`;
  } else {
    pdNum.textContent = "Withheld";
    pdNum.style.color = "var(--blue)";
    pdFoot.textContent = "Unscored — Gate 1 Document Check";
  }

  const foirNum = document.getElementById("off-foir-num");
  foirNum.textContent = fmtPct(dec.post_loan_foir);
  foirNum.style.color =
    dec.post_loan_foir != null && dec.post_loan_foir > 0.5 ? "var(--rose)" : "var(--text-main)";
  document.getElementById("off-foir-foot").textContent =
    `Paper Declared FOIR: ${fmtPct(data.naive_declared_foir)} · Cap: 50.0%`;

  const inc = dec.verified_monthly_income_inr || 1;
  const dPct = dec.verified_monthly_income_inr
    ? Math.min((data.application.declared_existing_emi_inr / inc) * 100, 100)
    : 0;
  const hPct = dec.verified_monthly_income_inr
    ? Math.min((data.undisclosed_monthly_emi_inr / inc) * 100, Math.max(0, 100 - dPct))
    : 0;
  const pPct = dec.verified_monthly_income_inr
    ? Math.min((dec.proposed_emi_inr / inc) * 100, Math.max(0, 100 - dPct - hPct))
    : 0;
  document.getElementById("off-bar-decl").style.width = `${dPct}%`;
  document.getElementById("off-bar-hid").style.width = `${hPct}%`;
  document.getElementById("off-bar-prop").style.width = `${pPct}%`;

  document.getElementById("off-inc-num").textContent = fmtINR(dec.verified_monthly_income_inr);
  const debtFoot = document.getElementById("off-debt-foot");
  debtFoot.textContent = `Declared EMI: ${fmtINR(data.application.declared_existing_emi_inr)} · Undisclosed Bank EMI: ${fmtINR(data.undisclosed_monthly_emi_inr)}`;
  debtFoot.style.color = data.undisclosed_monthly_emi_inr > 0 ? "var(--rose)" : "var(--text-body)";

  const rBox = document.getElementById("off-reasons-box");
  if (ov.officer_reason_descriptions && ov.officer_reason_descriptions.length) {
    rBox.innerHTML = ov.officer_reason_descriptions
      .map(
        (d, i) =>
          `<div style="padding:12px 16px; border-radius:10px; background:var(--amber-soft); border:1px solid var(--amber-border); font-size:13.5px;"><strong>${escapeHtml(dec.reason_codes[i])}</strong> — ${escapeHtml(d)}</div>`
      )
      .join("");
  } else {
    rBox.innerHTML = `<div style="padding:14px 16px; border-radius:10px; background:var(--emerald-soft); border:1px solid var(--emerald-border); color:var(--emerald); font-weight:600; font-size:13.5px;">✓ All eligibility, salary verification, FOIR (≤ 50%), and Statistical PD (≤ 6%) gates passed cleanly.</div>`;
  }

  const wfBox = document.getElementById("off-whatif-box");
  const wfList = document.getElementById("off-whatif-list");
  if (dec.paths_forward && dec.paths_forward.length) {
    wfBox.style.display = "block";
    wfList.innerHTML = renderWayCardsHtml(dec.paths_forward, true);
    bindWayButtons(wfList, dec.paths_forward, true);
  } else {
    wfBox.style.display = "none";
  }

  // Update dispatch button label contextually
  document.getElementById("btn-dispatch-plan-a").textContent =
    dec.paths_forward && dec.paths_forward.length
      ? "📨 Send Plan A Counter-Offer to Customer"
      : "✅ Send Pre-Sanction Update to Customer";

  // WOE Risk Drivers
  const woeEl = document.getElementById("off-woe-rows");
  if (ov.statistical_pd && ov.statistical_pd.top_risk_drivers.length) {
    woeEl.innerHTML = ov.statistical_pd.top_risk_drivers
      .map((d) => {
        const imp = d.log_odds_impact;
        const wPct = Math.min(Math.abs(imp) / 0.75, 1) * 48;
        const left = imp < 0 ? 50 - wPct : 50;
        const col = imp <= 0 ? "#0d9488" : "#e11d48";
        return `
          <div class="woe-row">
            <div>
              <strong style="color:var(--text-main);">${escapeHtml(d.feature_name)}</strong>
              <div style="font-size:11.5px; color:var(--text-muted);">Value: ${d.raw_value} · WOE: ${d.woe_value}</div>
            </div>
            <div class="woe-track">
              <div class="woe-mid"></div>
              <div class="woe-fill" style="left:${left}%; width:${wPct}%; background:${col};"></div>
            </div>
            <div style="text-align:right; font-weight:700; color:${col}; font-family:monospace;">
              ${imp > 0 ? "+" : ""}${imp.toFixed(3)}
            </div>
          </div>
        `;
      })
      .join("");
  } else {
    woeEl.innerHTML = `<p class="section-sub">PD drivers withheld because Gate 1 document readability/history check triggered Manual Review.</p>`;
  }

  // Payslip & Ledger
  document.getElementById("off-ps-caption").textContent =
    `Redacted Payslip (Readable: ${rep.payslip_readable ? "Yes" : "No"} · Confidence: ${(rep.extraction_confidence * 100).toFixed(0)}%)`;
  const psImg = document.getElementById("off-ps-img");
  if (data.redacted_payslip_base64) {
    psImg.src = "data:image/png;base64," + data.redacted_payslip_base64;
    psImg.style.display = "block";
  } else {
    psImg.style.display = "none";
  }

  const obsEl = document.getElementById("off-obs-list");
  const warns = (rep.warnings || []).map(
    (w) => `<div style="padding:10px 12px; border-radius:9px; background:var(--rose-soft); border:1px solid var(--rose-border); color:var(--rose); font-size:12.5px;">⚠️ ${escapeHtml(w)}</div>`
  );
  const obs = (rep.observations || []).map(
    (o) => `<div style="padding:10px 12px; border-radius:9px; background:var(--emerald-soft); border:1px solid var(--emerald-border); color:var(--emerald); font-size:12.5px;">✓ ${escapeHtml(o)}</div>`
  );
  obsEl.innerHTML = [...warns, ...obs].join("");

  renderBankLedger();
}

function renderBankLedger() {
  if (!state.currentData) return;
  const txns = state.currentData.scrubbed_transactions || [];
  const emiKw = ["EMI", "LOAN", "NACH", "ACH-DR", "AUTOPAY", "BNPL", "NBFC", "INSTALLMENT"];
  const rows = txns.filter((t) => {
    const u = t.masked_narration.toUpperCase();
    if (state.ledgerFilter === "emi") return t.direction === "DEBIT" && emiKw.some((k) => u.includes(k));
    if (state.ledgerFilter === "salary") return t.direction === "CREDIT" && u.includes("SALARY");
    return true;
  });

  document.getElementById("off-ledger-tbody").innerHTML = rows
    .map((t) => {
      const u = t.masked_narration.toUpperCase();
      const isEmi = t.direction === "DEBIT" && emiKw.some((k) => u.includes(k));
      const isSal = t.direction === "CREDIT" && u.includes("SALARY");
      const cls = isEmi ? "hl-emi" : isSal ? "hl-sal" : "";
      return `
        <tr class="${cls}">
          <td style="font-family:monospace; font-weight:700;">${escapeHtml(t.txn_id)}</td>
          <td>${escapeHtml(t.date)}</td>
          <td>${escapeHtml(t.masked_narration)}</td>
          <td style="font-weight:600; color:${t.direction === "CREDIT" ? "var(--emerald)" : "var(--text-body)"};">${t.direction}</td>
          <td style="font-weight:700;">${fmtINR(t.amount_inr)}</td>
          <td style="color:var(--text-muted);">${fmtINR(t.balance_after_inr)}</td>
        </tr>
      `;
    })
    .join("");
}

function lookupDecileText(pd) {
  if (!state.modelCard) return "Scored";
  const table = state.modelCard.metrics.test.decile_calibration_table || [];
  for (const r of table) {
    if (pd >= r.min_pd && pd <= r.max_pd) {
      return `Decile D${String(r.risk_decile).padStart(2, "0")} (${r.lift.toFixed(2)}x Lift)`;
    }
  }
  return pd < 0.025 ? "Decile D10 (Safest 10%)" : "Decile D01 (Top 10% Risk)";
}

/* Screen 4: Model Validation */
function renderGovernance(card) {
  const tm = card.metrics.test;
  document.getElementById("gov-kpis").innerHTML = `
    <div class="metric-card"><div class="metric-label">Holdout ROC-AUC</div><div class="metric-number">${tm.roc_auc.toFixed(4)}</div><div class="metric-foot">Out-of-sample discrimination</div></div>
    <div class="metric-card"><div class="metric-label">Gini</div><div class="metric-number">${(tm.gini * 100).toFixed(2)}%</div><div class="metric-foot">2 × AUC − 1</div></div>
    <div class="metric-card"><div class="metric-label">KS Statistic</div><div class="metric-number">${(tm.ks_statistic * 100).toFixed(2)}%</div><div class="metric-foot">47.1% bads in top 2 deciles</div></div>
    <div class="metric-card"><div class="metric-label">Brier Score</div><div class="metric-number">${tm.brier_score.toFixed(4)}</div><div class="metric-foot">Platt sigmoid calibrated</div></div>
    <div class="metric-card"><div class="metric-label">Mean Pred vs. Obs</div><div class="metric-number">${(tm.mean_predicted_pd * 100).toFixed(2)}%</div><div class="metric-foot">Observed: ${(tm.observed_default_rate * 100).toFixed(2)}%</div></div>
  `;

  const deciles = tm.decile_calibration_table || [];
  const maxR = Math.max(...deciles.map((d) => Math.max(d.mean_predicted_pd, d.observed_default_rate)), 0.2);
  const bars = deciles
    .map((d, i) => {
      const x = 30 + i * 44;
      const hp = Math.round((d.mean_predicted_pd / maxR) * 135);
      const ho = Math.round((d.observed_default_rate / maxR) * 135);
      return `
        <g>
          <rect x="${x}" y="${155 - hp}" width="14" height="${hp}" rx="3" fill="#2563eb" />
          <rect x="${x + 16}" y="${155 - ho}" width="14" height="${ho}" rx="3" fill="#0d9488" />
          <text x="${x + 15}" y="172" text-anchor="middle" fill="#64748b" font-size="10.5" font-weight="600">D${d.risk_decile}</text>
        </g>
      `;
    })
    .join("");
  document.getElementById("gov-decile-svg").innerHTML = `
    <svg viewBox="0 0 480 182" width="100%" height="182">
      <line x1="22" y1="155" x2="470" y2="155" stroke="#cbd5e1" />
      ${bars}
    </svg>
  `;

  const pillsEl = document.getElementById("gov-feat-pills");
  pillsEl.innerHTML = (card.selected_features || [])
    .map(
      (f) =>
        `<button type="button" class="prompt-chip" style="${f === state.activeWoeFeature ? "background:#0d9488; color:#fff; border-color:#0d9488;" : ""}" data-wf="${escapeHtml(f)}">${escapeHtml(f)}</button>`
    )
    .join("");
  pillsEl.querySelectorAll("button").forEach((b) => {
    b.addEventListener("click", () => {
      state.activeWoeFeature = b.dataset.wf;
      renderGovernance(state.modelCard);
    });
  });

  const det = card.woe_bin_details?.[state.activeWoeFeature];
  if (det) {
    const mBad = Math.max(...det.bad_rates, 0.14);
    document.getElementById("gov-woe-bars").innerHTML = `
      <div style="font-size:12.5px; color:var(--text-muted); margin-bottom:8px;">Direction: <strong>${det.direction}</strong> · IV: <strong>${det.iv.toFixed(4)}</strong></div>
      ${det.bin_labels
        .map((lbl, i) => {
          const br = det.bad_rates[i];
          const w = det.woe_values[i];
          const wPct = Math.round((br / mBad) * 100);
          return `
            <div style="display:grid; grid-template-columns:96px 1fr 132px; gap:10px; align-items:center; padding:5px 0; font-size:12px;">
              <span style="font-family:monospace; font-weight:600;">${escapeHtml(lbl)}</span>
              <div style="height:12px; background:var(--bg-muted); border-radius:99px; overflow:hidden;">
                <div style="height:100%; width:${wPct}%; background:var(--brand);"></div>
              </div>
              <span style="text-align:right; font-family:monospace;">Bad ${(br * 100).toFixed(1)}% · WOE ${w >= 0 ? "+" : ""}${w.toFixed(2)}</span>
            </div>
          `;
        })
        .join("")}
    `;
  }

  document.getElementById("gov-decile-tbody").innerHTML = deciles
    .map(
      (d) => `
      <tr>
        <td style="font-weight:700;">D${String(d.risk_decile).padStart(2, "0")}</td>
        <td>${d.count}</td>
        <td style="font-family:monospace;">${(d.min_pd * 100).toFixed(2)}% – ${(d.max_pd * 100).toFixed(2)}%</td>
        <td style="color:var(--blue); font-weight:600;">${(d.mean_predicted_pd * 100).toFixed(2)}%</td>
        <td style="color:var(--emerald); font-weight:600;">${(d.observed_default_rate * 100).toFixed(2)}%</td>
        <td>${d.bads}</td>
        <td>${(d.cum_bad_capture_pct * 100).toFixed(1)}%</td>
        <td>${(d.decile_ks * 100).toFixed(1)}%</td>
        <td style="font-weight:700;">${d.lift.toFixed(2)}x</td>
      </tr>
    `
    )
    .join("");

  document.getElementById("gov-rationale").textContent = card.governance_selection_rationale || "";
  const champ = {
    model_name: "WOE + LogisticRegression (Champion)",
    status: "Production Champion",
    train_roc_auc: card.metrics.train.roc_auc,
    test_roc_auc: tm.roc_auc,
    test_ks_statistic: tm.ks_statistic,
    test_brier_score: tm.brier_score,
    test_mean_decile_calibration_gap: tm.mean_decile_calibration_gap,
  };
  document.getElementById("gov-challenger-tbody").innerHTML = [
    champ,
    ...(card.challenger_benchmarks || []),
  ]
    .map(
      (r, idx) => `
      <tr style="${idx === 0 ? "background:var(--emerald-soft);" : ""}">
        <td style="font-weight:700;">${escapeHtml(r.model_name)}</td>
        <td>${escapeHtml(r.status)}</td>
        <td>${r.train_roc_auc.toFixed(4)}</td>
        <td style="font-weight:700; color:${idx === 0 ? "var(--emerald)" : "var(--text-main)"};">${r.test_roc_auc.toFixed(4)}</td>
        <td>${(r.test_ks_statistic * 100).toFixed(2)}%</td>
        <td>${r.test_brier_score.toFixed(4)}</td>
        <td>${(r.test_mean_decile_calibration_gap * 100).toFixed(2)}%</td>
      </tr>
    `
    )
    .join("");
}

function bindEvents() {
  document.getElementById("brand-home").addEventListener("click", () => switchScreen("apply"));

  document.querySelectorAll(".journey-step").forEach((btn) => {
    btn.addEventListener("click", () => switchScreen(btn.dataset.screen));
  });

  // Global Language Selector (Instant <5ms localization without re-extracting or changing App ID!)
  document.getElementById("global-lang").addEventListener("change", async (e) => {
    stopAnySpeech();
    state.language = e.target.value;
    state.askedQuestions = [];
    applyUILanguageLabels();

    if (state.currentData) {
      const baseEn =
        state.currentData.english_customer_view || state.currentData.customer_view;
      state.currentData.english_customer_view = baseEn;
      const res = await fetch("/api/localize-customer", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          english_customer_view: baseEn,
          outcome: state.currentData.officer_view.outcome,
          language: state.language,
        }),
      });
      if (res.ok) {
        const loc = await res.json();
        state.currentData.customer_view = loc.customer_view;
        state.currentData.initial_suggested_questions = loc.suggested_questions;
        renderCustomerScreen(state.currentData);
      }
    }
  });

  // Tour
  document.getElementById("btn-start-tour").addEventListener("click", () => openTour(0, true));
  document.getElementById("btn-tour-close").addEventListener("click", closeTour);
  document.getElementById("btn-tour-prev").addEventListener("click", () => {
    if (state.tourIndex > 0) openTour(state.tourIndex - 1, true);
  });
  document.getElementById("btn-tour-next").addEventListener("click", () => {
    if (state.tourIndex < TOUR_STEPS.length - 1) openTour(state.tourIndex + 1, true);
    else {
      closeTour();
      switchScreen("apply");
    }
  });

  // Preset Chips
  document.querySelectorAll(".preset-chip").forEach((chip) => {
    chip.addEventListener("click", () => applyPresetSelection(chip.dataset.preset));
  });

  // Fresh Form Live EMI Synchronization
  document.getElementById("app-loan-num").addEventListener("input", (e) => {
    state.loanAmount = Number(e.target.value) || 0;
    document.getElementById("app-loan-slider").value = Math.min(state.loanAmount, 1200000);
    document.getElementById("app-est-emi").textContent =
      `${fmtINR(calcMonthlyEmi(state.loanAmount, state.tenure))}/mo`;
  });
  document.getElementById("app-loan-slider").addEventListener("input", (e) => {
    state.loanAmount = Number(e.target.value);
    document.getElementById("app-loan-num").value = state.loanAmount;
    document.getElementById("app-est-emi").textContent =
      `${fmtINR(calcMonthlyEmi(state.loanAmount, state.tenure))}/mo`;
  });
  document.querySelectorAll("#apply-tenure-pills .seg-pill").forEach((p) => {
    p.addEventListener("click", () => {
      state.tenure = Number(p.dataset.t);
      syncApplyFormUI();
    });
  });

  // Any manual typing switches preset pill visually to Custom if user customized values
  ["app-name", "app-salary", "app-emi", "app-age", "app-emp"].forEach((id) => {
    document.getElementById(id).addEventListener("input", () => {
      if (state.presetMode !== "custom") {
        state.presetMode = "custom";
        document.querySelectorAll(".preset-chip").forEach((c) => {
          c.classList.toggle("active", c.dataset.preset === "custom");
        });
      }
    });
  });

  document.getElementById("fresh-loan-form").addEventListener("submit", (e) => {
    e.preventDefault();
    runFreshApplicationSubmit(false);
  });

  // Customer Screen Actions, Voice, Re-Upload & Offer Acceptance
  document.getElementById("btn-speak-summary").addEventListener("click", (e) => {
    if (!state.currentData) return;
    const cv = state.currentData.customer_view;
    const fullText = [cv.status_headline, cv.plain_language_summary, ...(cv.customer_reasons || [])].join(". ");
    speakTextAloud(fullText, e.currentTarget);
  });
  document.getElementById("btn-speak-offer").addEventListener("click", (e) => {
    if (state.activeBankOffer) speakTextAloud(state.activeBankOffer.summary, e.currentTarget);
  });
  document.getElementById("btn-accept-bank-offer").addEventListener("click", acceptBankOfferAsCustomer);
  document.getElementById("btn-ask-about-offer").addEventListener("click", () => {
    askCustomerAssistant("Can you explain the Credit Team's Plan A offer and what happens if I accept it?");
  });

  document.getElementById("btn-toggle-reupload").addEventListener("click", () => {
    document.getElementById("cust-reupload-panel").classList.toggle("show");
  });
  document.getElementById("btn-submit-reupload").addEventListener("click", () =>
    submitCustomerReupload(false)
  );
  document.getElementById("btn-demo-instant-reupload").addEventListener("click", () =>
    submitCustomerReupload(true)
  );

  document
    .getElementById("btn-edit-application")
    .addEventListener("click", () => switchScreen("apply"));
  document.getElementById("btn-inspect-json").addEventListener("click", () => {
    const el = document.getElementById("cust-json-proof");
    el.style.display = el.style.display === "none" ? "block" : "none";
  });

  document.getElementById("btn-mic-input").addEventListener("click", startVoiceMicInput);
  document.getElementById("chat-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const inp = document.getElementById("chat-input");
    const q = inp.value.trim();
    if (q) {
      inp.value = "";
      askCustomerAssistant(q);
    }
  });

  // Officer Screen Controls & Two-Way Offer Dispatch
  document.getElementById("off-quick-borrower").addEventListener("change", async (e) => {
    const val = e.target.value;
    if (val !== "current") {
      applyPresetSelection(val);
      await rescoreActiveApplication();
    }
  });
  document.getElementById("btn-toggle-sim-drawer").addEventListener("click", () => {
    document.getElementById("off-sim-drawer").classList.toggle("open");
  });
  document.getElementById("off-inp-loan").addEventListener("input", (e) => {
    document.getElementById("off-lbl-loan").textContent = fmtINR(Number(e.target.value));
  });
  document.getElementById("off-inp-emp").addEventListener("input", (e) => {
    document.getElementById("off-lbl-emp").textContent = `${Number(e.target.value)}m`;
  });
  document.getElementById("btn-off-rescore").addEventListener("click", async () => {
    await runOfficerSandboxPreview({
      loanAmount: Number(document.getElementById("off-inp-loan").value),
      tenure: Number(document.getElementById("off-inp-tenure").value),
      empTenure: Number(document.getElementById("off-inp-emp").value),
      delinq: Number(document.getElementById("off-inp-delinq").value),
      clearedObligation: state.sandboxParams ? state.sandboxParams.clearedObligation : 0,
    });
  });
  document
    .getElementById("btn-off-reset")
    .addEventListener("click", resetOfficerSandboxToOriginal);
  document
    .getElementById("btn-banner-reset")
    .addEventListener("click", resetOfficerSandboxToOriginal);
  document
    .getElementById("btn-send-sandbox-offer")
    .addEventListener("click", dispatchPlanAToCustomer);

  document.getElementById("btn-dispatch-plan-a").addEventListener("click", dispatchPlanAToCustomer);
  document
    .getElementById("btn-dispatch-doc-req")
    .addEventListener("click", dispatchDocRequestToCustomer);

  document.querySelectorAll(".subtab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".subtab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".subtab-pane").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`sub-${btn.dataset.sub}`).classList.add("active");
    });
  });

  document.querySelectorAll("#off-ledger-filters button").forEach((b) => {
    b.addEventListener("click", () => {
      state.ledgerFilter = b.dataset.lf;
      renderBankLedger();
    });
  });

  // API Key Modal
  document.getElementById("btn-open-key").addEventListener("click", () =>
    document.getElementById("modal-key").classList.add("open")
  );
  document.querySelectorAll("[data-close]").forEach((b) => {
    b.addEventListener("click", () =>
      document.getElementById(b.dataset.close).classList.remove("open")
    );
  });

  document.getElementById("btn-save-key").addEventListener("click", async () => {
    const key = document.getElementById("inp-api-key").value.trim();
    const msg = document.getElementById("key-msg");
    msg.style.color = "var(--blue)";
    msg.textContent = "Testing live Gemini API connection...";
    const res = await fetch("/api/settings/gemini-key", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: key }),
    });
    const out = await res.json();
    if (res.ok) {
      msg.style.color = "var(--emerald)";
      msg.textContent = "✓ " + out.message;
      setEngineBadge(true);
      setTimeout(() => document.getElementById("modal-key").classList.remove("open"), 800);
      await rescoreActiveApplication();
    } else {
      msg.style.color = "var(--rose)";
      msg.textContent = "✕ " + (out.detail || "Invalid key");
    }
  });
}

document.addEventListener("DOMContentLoaded", initApp);
