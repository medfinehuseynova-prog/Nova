import os
import io
import json
import re




import base64
import streamlit as st
from google import genai
from PIL import Image, ImageEnhance, ImageFilter
import streamlit.components.v1 as components

st.set_page_config(page_title="Nova AI — Dynamic Theme & Animated Jennie", page_icon="💙", layout="centered")

env_key = os.environ.get("GEMINI_API_KEY", "")
if "api_key_saved" not in st.session_state:
    st.session_state.api_key_saved = env_key

if "active_theme" not in st.session_state:
    st.session_state.active_theme = "pink"

if "jennie_quote" not in st.session_state:
    st.session_state.jennie_quote = "Mən səni çox sevirəm! 💖"

THEMES = {
    "pink": {
        "name": "Pembe 🩷",
        "bg": "linear-gradient(-45deg, #fff0f6, #fbcfe8, #f9a8d4, #fce7f3, #ffd6e7)",
        "border": "#be185d",
        "accent": "#db2777",
        "soft": "#fff5f8",
        "pill": "#ffe4ef",
        "text": "#500724",
        "sub": "#831843",
        "bar": "#fbcfe8",
        "btn_bg": "#f9a8d4",
        "btn_hover": "#ec4899",
    },
    "blue": {
        "name": "Mavi 💙",
        "bg": "linear-gradient(-45deg, #eff6ff, #dbeafe, #bfdbfe, #e0f2fe, #bae6fd)",
        "border": "#1d4ed8",
        "accent": "#2563eb",
        "soft": "#f0f9ff",
        "pill": "#dbeafe",
        "text": "#172554",
        "sub": "#1e40af",
        "bar": "#bfdbfe",
        "btn_bg": "#93c5fd",
        "btn_hover": "#3b82f6",
    },
    "purple": {
        "name": "Mor 💜",
        "bg": "linear-gradient(-45deg, #faf5ff, #f3e8ff, #e9d5ff, #ede9fe, #ddd6fe)",
        "border": "#7e22ce",
        "accent": "#9333ea",
        "soft": "#faf5ff",
        "pill": "#f3e8ff",
        "text": "#3b0764",
        "sub": "#6b21a8",
        "bar": "#e9d5ff",
        "btn_bg": "#d8b4fe",
        "btn_hover": "#a855f7",
    },
    "mint": {
        "name": "Nane 💚",
        "bg": "linear-gradient(-45deg, #ecfdf5, #d1fae5, #a7f3d0, #f0fdf4, #bbf7d0)",
        "border": "#047857",
        "accent": "#059669",
        "soft": "#ecfdf5",
        "pill": "#d1fae5",
        "text": "#064e3b",
        "sub": "#065f46",
        "bar": "#a7f3d0",
        "btn_bg": "#6ee7b7",
        "btn_hover": "#10b981",
    },
}

# URL query param ile kenar emoji tıklamalarını yakala
qp_theme = st.query_params.get("theme", "")
if qp_theme in THEMES and st.session_state.active_theme != qp_theme:
    st.session_state.active_theme = qp_theme

t = THEMES.get(st.session_state.active_theme, THEMES["pink"])

st.markdown(f"""
<style>
    @keyframes themeFlow {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}
    @keyframes memeFloat {{
        0%, 100% {{ transform: translateY(0px) rotate(-2deg); }}
        50% {{ transform: translateY(-7px) rotate(3deg); }}
    }}
    @keyframes grinchBob {{
        0%, 100% {{ transform: translateY(0px) scale(1); }}
        50% {{ transform: translateY(-5px) scale(1.02); }}
    }}

    .stApp, .main, [data-testid="stAppViewContainer"], [data-testid="stDecoration"], .block-container {{
        background: {t["bg"]} !important;
        background-size: 350% 350% !important;
        animation: themeFlow 12s ease infinite !important;
        color: {t["text"]} !important;
    }}
    .stApp {{
        border-left: 14px solid {t["border"]} !important;
        border-right: 14px solid {t["border"]} !important;
    }}

    .meme-side-col {{
        position: fixed;
        top: 66px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        z-index: 999;
    }}
    .meme-side-left {{ left: 16px; }}
    .meme-side-right {{ right: 16px; }}

    .meme-link-btn {{
        text-decoration: none !important;
        background: {t["soft"]};
        border: 2.5px solid {t["border"]};
        border-radius: 16px;
        padding: 7px 9px;
        min-width: 66px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
        animation: memeFloat 3.8s ease-in-out infinite;
        display: block;
        transition: transform 0.15s ease;
    }}
    .meme-link-btn:hover {{
        transform: scale(1.08);
    }}
    .meme-link-emoji {{
        font-size: 1.35rem;
        line-height: 1.1;
        display: block;
    }}
    .meme-link-tag {{
        font-size: 0.68rem;
        font-weight: 800;
        color: {t["sub"]};
        display: block;
        margin-top: 2px;
    }}

    .stApp header,
    .stApp [data-testid="stHeader"],
    .stApp [data-testid="stToolbar"],
    .stApp [data-testid="stBottom"],
    .stApp [data-testid="stBottom"] > div,
    .stApp [data-testid="stBottom"] > div > div {{
        background: {t["bar"]} !important;
        background-color: {t["bar"]} !important;
        color: {t["text"]} !important;
    }}

    [data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
        background: linear-gradient(180deg, {t["soft"]} 0%, {t["bar"]} 100%) !important;
        border-right: 3px solid {t["border"]} !important;
    }}
    [data-testid="stSidebar"] * {{
        color: {t["text"]} !important;
    }}

    input, textarea, [data-baseweb="select"] > div, [data-testid="stFileUploaderDropzone"] {{
        background-color: {t["soft"]} !important;
        color: {t["text"]} !important;
        border-color: {t["border"]} !important;
    }}

    [data-testid="stChatInput"], [data-testid="stChatInput"] > div, [data-testid="stChatInput"] textarea {{
        background-color: #ffffff !important;
        color: {t["text"]} !important;
        border-color: {t["border"]} !important;
    }}
    [data-testid="stChatInput"] > div {{
        border: 2.5px solid {t["border"]} !important;
        border-radius: 18px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.12) !important;
    }}

    .grinch-top-card {{
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 14px;
        background: {t["soft"]};
        border: 2.5px solid {t["border"]};
        border-radius: 24px;
        padding: 12px 18px;
        margin: 0 auto 12px auto;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.12);
        animation: grinchBob 3.4s ease-in-out infinite;
    }}
    .grinch-say {{
        background: {t["border"]};
        color: #ffffff;
        font-weight: 800;
        font-size: 1.05rem;
        padding: 8px 16px;
        border-radius: 16px;
    }}

    .main-title {{
        font-size: 2.35rem;
        font-weight: 800;
        color: {t["border"]};
        text-align: center;
        margin-bottom: 0.2rem;
    }}
    .sub-title {{
        text-align: center;
        color: {t["sub"]};
        margin-bottom: 1rem;
        font-size: 0.98rem;
        font-weight: 600;
    }}
    [data-testid="stChatMessage"] {{
        background-color: {t["soft"]} !important;
        border-radius: 22px !important;
        padding: 14px 16px !important;
        border: 2px solid {t["accent"]} !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.10) !important;
        color: {t["text"]} !important;
    }}
    [data-testid="stChatMessage"] * {{
        color: {t["text"]} !important;
    }}
    .stButton > button, .stDownloadButton > button {{
        background-color: {t["btn_bg"]} !important;
        color: {t["text"]} !important;
        border: 2px solid {t["border"]} !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        background-color: {t["btn_hover"]} !important;
        color: #ffffff !important;
    }}
</style>
""", unsafe_allow_html=True)

# Sol ve sağ kenar emojileri — basınca temayı değiştirir!
left_theme_memes = [
    ("💙", "MAVİ", "blue"),
    ("🩷", "PEMBE", "pink"),
    ("💜", "MOR", "purple"),
    ("💚", "NANE", "mint"),
    ("🌈🐹", "MAVİ", "blue"),
]
right_theme_memes = [
    ("🌊💎", "MAVİ", "blue"),
    ("💅✨", "PEMBE", "pink"),
    ("🦄🔮", "MOR", "purple"),
    ("🍃🐸", "NANE", "mint"),
    ("🥺💖", "PEMBE", "pink"),
]

st.markdown(
    '<div class="meme-side-col meme-side-left">' +
    "".join([
        f'<a class="meme-link-btn" href="?theme={th}" target="_self" style="animation-delay:{i*0.35}s;">'
        f'<span class="meme-link-emoji">{em}</span><span class="meme-link-tag">{tg}</span></a>'
        for i, (em, tg, th) in enumerate(left_theme_memes)
    ]) +
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="meme-side-col meme-side-right">' +
    "".join([
        f'<a class="meme-link-btn" href="?theme={th}" target="_self" style="animation-delay:{(i+2)*0.35}s;">'
        f'<span class="meme-link-emoji">{em}</span><span class="meme-link-tag">{tg}</span></a>'
        for i, (em, tg, th) in enumerate(right_theme_memes)
    ]) +
    '</div>',
    unsafe_allow_html=True
)

st.markdown(f"""
<div class="grinch-top-card">
    <div style="font-size:2.4rem;">💚🎅</div>
    <div class="grinch-say">🎄 Yeni iliniz mübarek olsun! ✨</div>
</div>
""", unsafe_allow_html=True)

def animated_jennie_character(quote_text="Mən səni çox sevirəm! 💖", theme_accent="#db2777", theme_soft="#fff5f8", theme_border="#be185d", theme_text="#500724"):
    safe_quote = json.dumps(quote_text)
    components.html(f"""
    <div style="
        display:flex;
        align-items:center;
        justify-content:center;
        gap:16px;
        background: {theme_soft};
        border: 2.5px solid {theme_border};
        border-radius: 24px;
        padding: 12px 18px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
        margin-bottom: 10px;
        font-family: sans-serif;
    ">
        <div style="position:relative; width:108px; height:120px; flex-shrink:0;">
            <svg viewBox="0 0 124 138" width="108" height="120" style="overflow:visible;">
                <style>
                    @keyframes jennieHop {{
                        0%, 100% {{ transform: translateY(0px) rotate(-1.5deg); }}
                        50% {{ transform: translateY(-7px) rotate(1.5deg); }}
                    }}
                    @keyframes jennieWave {{
                        0%, 100% {{ transform: rotate(0deg); transform-origin: 94px 86px; }}
                        50% {{ transform: rotate(-28deg); transform-origin: 94px 86px; }}
                    }}
                    @keyframes jennieBlink {{
                        0%, 90%, 100% {{ transform: scaleY(1); }}
                        95% {{ transform: scaleY(0.1); }}
                    }}
                    @keyframes jennieHeart {{
                        0% {{ transform: translateY(0px) scale(0.8); opacity: 1; }}
                        100% {{ transform: translateY(-24px) scale(1.25); opacity: 0; }}
                    }}
                    .j-hop {{ animation: jennieHop 2.1s ease-in-out infinite; }}
                    .j-wave {{ animation: jennieWave 1.35s ease-in-out infinite; }}
                    .j-blink {{ animation: jennieBlink 3.4s infinite; transform-origin: center; }}
                    .j-heart {{ animation: jennieHeart 1.9s ease-out infinite; }}
                </style>
                <g class="j-hop">
                    <path d="M26 54 Q24 18 62 18 Q100 18 98 54 L104 114 L20 114 Z" fill="#2e1065" stroke="{theme_border}" stroke-width="2.5"/>
                    <path d="M38 98 Q62 86 86 98 L94 130 L30 130 Z" fill="{theme_accent}" stroke="{theme_border}" stroke-width="2.5"/>
                    <path d="M38 100 L22 116" stroke="#ffffff" stroke-width="8" stroke-linecap="round"/>
                    <g class="j-wave">
                        <path d="M86 100 L106 78" stroke="#ffffff" stroke-width="8" stroke-linecap="round"/>
                        <circle cx="108" cy="76" r="6.5" fill="#ffffff" stroke="{theme_border}" stroke-width="2"/>
                    </g>
                    <circle cx="62" cy="54" r="26" fill="#fff1f2" stroke="{theme_border}" stroke-width="2.5"/>
                    <path d="M36 48 Q48 34 62 46 Q76 34 88 48 Q80 28 62 28 Q44 28 36 48 Z" fill="#2e1065"/>
                    <polygon points="62,24 47,15 50,30" fill="{theme_accent}" stroke="{theme_border}" stroke-width="2"/>
                    <polygon points="62,24 77,15 74,30" fill="{theme_accent}" stroke="{theme_border}" stroke-width="2"/>
                    <circle cx="62" cy="24" r="5" fill="{theme_border}"/>
                    <g class="j-blink">
                        <circle cx="52" cy="56" r="4.2" fill="{theme_text}"/>
                        <circle cx="72" cy="56" r="4.2" fill="{theme_text}"/>
                        <circle cx="53.3" cy="54.5" r="1.5" fill="#ffffff"/>
                        <circle cx="73.3" cy="54.5" r="1.5" fill="#ffffff"/>
                    </g>
                    <ellipse cx="45" cy="63" rx="5" ry="3" fill="{theme_accent}" opacity="0.55"/>
                    <ellipse cx="79" cy="63" rx="5" ry="3" fill="{theme_accent}" opacity="0.55"/>
                    <path d="M55 66 Q62 73 69 66" fill="none" stroke="{theme_border}" stroke-width="2.5" stroke-linecap="round"/>
                </g>
                <text x="95" y="24" font-size="17" class="j-heart">💖</text>
            </svg>
        </div>
        <div style="flex:1;">
            <div style="font-size:0.82rem; font-weight:800; color:{theme_border}; margin-bottom:4px;">
                ✨ Kodla Animasyonlu Jennie
            </div>
            <div id="jennieSayBox" style="
                background:#ffffff;
                border:2px solid {theme_accent};
                border-radius:16px;
                padding:10px 14px;
                color:{theme_text};
                font-size:1rem;
                font-weight:700;
            "></div>
        </div>
    </div>
    <script>
        (function() {{
            const box = document.getElementById("jennieSayBox");
            if (box) box.textContent = {safe_quote};
        }})();
    </script>
    """, height=142)

def prepare_speech_text(text):
    t = re.sub(r"[🌸✨🎀🌷🩷💖💕💗💓💞💝🤍❤️🧡💛💚💙💜🖤🤎💅🥺🧸😭🫠🎄💚🎅🌈🐹🐱⏳😳🚗💛👧🌊💎🦄🔮🍃🐸]+", "", text)
    t = t.replace("*", "").replace("#", "").replace("`", "").replace("_", " ")
    t = re.sub(r"\b[a-zA-ZəğüşıöçƏĞÜŞIÖÇ]{12,}\b", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t

def speak_ai_reply(text, lang="tr-TR", rate=1.0, pitch=1.18, voice_hint="auto"):
    clean_text = prepare_speech_text(text)
    if not clean_text:
        return
    safe_text = json.dumps(clean_text)
    safe_hint = json.dumps(voice_hint)

    components.html(f"""
    <script>
        (function() {{
            const synth = window.parent.speechSynthesis;
            if (!synth) return;
            synth.cancel();

            const fullText = {safe_text};
            const hint = {safe_hint};
            const targetLang = "{lang}";

            function pickVoice() {{
                const voices = synth.getVoices() || [];
                if (!voices.length) return null;

                if (hint && hint !== "auto") {{
                    const exact = voices.find(v => v.name.toLowerCase().includes(hint.toLowerCase()));
                    if (exact) return exact;
                }}

                const langPrefix = targetLang.slice(0, 2).toLowerCase();
                const preferredNames = ["Yelda", "Yaprak", "Siri", "Google", "Natural", "Enhanced"];

                const sameLang = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith(langPrefix));
                for (const p of preferredNames) {{
                    const found = sameLang.find(v => v.name.toLowerCase().includes(p.toLowerCase()));
                    if (found) return found;
                }}
                if (sameLang.length) return sameLang[0];

                const trVoices = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith("tr"));
                for (const p of preferredNames) {{
                    const found = trVoices.find(v => v.name.toLowerCase().includes(p.toLowerCase()));
                    if (found) return found;
                }}
                if (trVoices.length) return trVoices[0];

                return voices[0];
            }}

            function runSpeak() {{
                const chosen = pickVoice();
                const utter = new SpeechSynthesisUtterance(fullText);
                utter.lang = chosen ? chosen.lang : targetLang;
                if (chosen) utter.voice = chosen;
                utter.rate = {rate};
                utter.pitch = {pitch};
                synth.speak(utter);
            }}

            if ((synth.getVoices() || []).length > 0) {{
                setTimeout(runSpeak, 120);
            }} else {{
                synth.onvoiceschanged = () => {{
                    synth.onvoiceschanged = null;
                    runSpeak();
                }};
                setTimeout(runSpeak, 250);
            }}
        }})();
    </script>
    """, height=0)

def stop_speaking():
    components.html("""
    <script>
        if (window.parent.speechSynthesis) {
            window.parent.speechSynthesis.cancel();
        }
    </script>
    """, height=0)

def beautify_image(pil_img, style_mode="Canlı & Parlak ✨"):
    img = pil_img.convert("RGB")
    if style_mode == "Canlı & Parlak ✨":
        img = ImageEnhance.Brightness(img).enhance(1.10)
        img = ImageEnhance.Contrast(img).enhance(1.15)
        img = ImageEnhance.Color(img).enhance(1.26)
        img = ImageEnhance.Sharpness(img).enhance(1.18)
    elif style_mode == "Mavi / Pembe Glow 💙🩷":
        img = ImageEnhance.Brightness(img).enhance(1.08)
        img = ImageEnhance.Contrast(img).enhance(1.12)
        img = ImageEnhance.Color(img).enhance(1.22)
    elif style_mode == "Yumuşak Portre 🌸":
        soft = img.filter(ImageFilter.GaussianBlur(radius=1.2))
        img = Image.blend(img, soft, 0.25)
        img = ImageEnhance.Brightness(img).enhance(1.07)
        img = ImageEnhance.Color(img).enhance(1.16)
    return img

def voice_input_widget(lang="az-AZ", auto_send=True):
    components.html(f"""
    <div style="display:flex; align-items:center; gap:10px; background:#ffffff; border:2px solid {t["border"]}; border-radius:16px; padding:10px 14px; box-shadow:0 3px 12px rgba(0,0,0,0.10); font-family:sans-serif; color:{t["text"]};">
        <button id="micBtn" type="button" style="background:{t["border"]}; color:#ffffff; border:none; border-radius:12px; padding:8px 15px; font-weight:700; cursor:pointer;">
            🎙️ Səsli Danış
        </button>
        <span id="micStatus" style="font-size:0.9rem; color:{t["sub"]}; font-weight:600;">Bas və danış (yalnız AI cavabı səslənir)</span>
    </div>
    <script>
        (function() {{
            const btn = document.getElementById("micBtn");
            const status = document.getElementById("micStatus");
            const SpeechRecognition = window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
            if (!SpeechRecognition) {{
                status.textContent = "Səsli giriş üçün Chrome və ya Safari istifadə edin.";
                btn.disabled = true;
                return;
            }}
            const rec = new SpeechRecognition();
            rec.lang = "{lang}";
            rec.interimResults = true;
            rec.continuous = false;
            rec.maxAlternatives = 1;

            btn.onclick = () => {{
                status.textContent = "✨ Dinləyirəm...";
                rec.start();
            }};

            rec.onresult = (event) => {{
                let transcript = "";
                for (let i = event.resultIndex; i < event.results.length; i++) {{
                    transcript += event.results[i][0].transcript;
                }}
                status.textContent = "✨ " + transcript;
                const doc = window.parent.document;
                const textarea = doc.querySelector('[data-testid="stChatInput"] textarea');
                if (textarea) {{
                    const nativeSetter = Object.getOwnPropertyDescriptor(window.parent.HTMLTextAreaElement.prototype, "value").set;
                    nativeSetter.call(textarea, transcript);
                    textarea.dispatchEvent(new Event("input", {{ bubbles: true }}));
                    if (event.results[event.results.length - 1].isFinal && {str(auto_send).lower()}) {{
                        setTimeout(() => {{
                            const sendBtn = doc.querySelector('[data-testid="stChatInput"] button');
                            if (sendBtn && !sendBtn.disabled) sendBtn.click();
                        }}, 250);
                    }}
                }}
            }};

            rec.onerror = (e) => {{
                status.textContent = "Mikrofon: " + e.error;
            }};
        }})();
    </script>
    """, height=66)

with st.sidebar:
    st.markdown("### 🎨 Tema Seçimi")
    chosen_theme_key = st.selectbox(
        "Rəng teması:",
        options=list(THEMES.keys()),
        index=list(THEMES.keys()).index(st.session_state.active_theme),
        format_func=lambda k: THEMES[k]["name"]
    )
    if chosen_theme_key != st.session_state.active_theme:
        st.session_state.active_theme = chosen_theme_key
        st.query_params["theme"] = chosen_theme_key
        st.rerun()

    st.markdown("### 🔑 Tənzimləmələr")
    api_key_input = st.text_input(
        "Google Gemini API Açarınız:",
        value=st.session_state.api_key_saved,
        type="password",
        placeholder="AQ.Ab8..."
    )
    if st.button("💾 Açarımı Yadda Saxla", use_container_width=True):
        st.session_state.api_key_saved = api_key_input.strip()
        st.success("API açarı saxlandı!")

    api_key = api_key_input.strip() or st.session_state.api_key_saved

    st.markdown("### ✨ Jennie Sözü")
    jennie_line_choice = st.selectbox(
        "Jennie nə desin?",
        [
            "Mən səni çox sevirəm! 💖",
            "Aşko, mavi temada da çok tatlıyız! 💙",
            "Balım, səninlə hər şey şirindir! 💅",
            "Ciğerim, yeni iliniz mübarek olsun! 🎄"
        ],
        index=0
    )
    if st.button("💖 Jennie Sözünü Güncəllə", use_container_width=True):
        st.session_state.jennie_quote = jennie_line_choice

    st.markdown("### 😂 Xarakter & Mizah")
    vibe_mode = st.selectbox(
        "Xitab & Üslub:",
        [
            "Aşko, balım, ciyərim 💕",
            "Full mizah & zarafat 😂",
            "Şirin + sarkastik 💅",
            "Səmimi dost kimi 🌸"
        ],
        index=0
    )
    humor_level = st.slider("Mizah səviyyəsi", min_value=1, max_value=10, value=8, step=1)

    st.markdown("### 🎙️ AI Cavab Səsi")
    mic_lang = st.selectbox("Mikrofon dili:", ["az-AZ", "tr-TR", "en-US"], index=0)
    speak_lang = st.selectbox("Oxuma dili:", ["tr-TR", "az-AZ", "en-US"], index=0)
    voice_profile = st.selectbox(
        "Səs seçimi:",
        ["Yumşaq & Şirin 🌸", "Təbii Orta 🩷", "İncə & Canlı ✨", "Sakit Ton 🌷"],
        index=0
    )
    custom_voice_name = st.text_input("Xüsusi səs adı:", placeholder="məs. Yelda / Siri")
    auto_speak = st.checkbox("🔊 Yalnız AI cavabını səsləndir", value=True)
    auto_send_voice = st.checkbox("⚡ Səsi bitirəndə göndər", value=True)
    speech_rate = st.slider("Danışıq sürəti", min_value=0.8, max_value=1.25, value=1.0, step=0.02)

    if voice_profile == "Yumşaq & Şirin 🌸":
        pitch_val = 1.22
    elif voice_profile == "Təbii Orta 🩷":
        pitch_val = 1.05
    elif voice_profile == "İncə & Canlı ✨":
        pitch_val = 1.28
    else:
        pitch_val = 0.94

    voice_hint_val = custom_voice_name.strip() if custom_voice_name.strip() else "auto"

    if st.button("🔊 Bu Səsi Sına", use_container_width=True):
        speak_ai_reply("Mən səni çox sevirəm! Sesimi beğendin mi aşko?", lang=speak_lang, rate=speech_rate, pitch=pitch_val, voice_hint=voice_hint_val)
    if st.button("⏹️ Səsi Dayandır", use_container_width=True):
        stop_speaking()

    st.markdown("### 🖼️ Şəkil & GIF Əlavə Et")
    uploaded_media = st.file_uploader("Şəkil və ya GIF yüklə:", type=["png", "jpg", "jpeg", "webp", "gif"])
    beauty_style = st.selectbox("Şəkil düzəltmə effekti:", ["Canlı & Parlak ✨", "Mavi / Pembe Glow 💙🩷", "Yumuşak Portre 🌸"], index=0)

    if uploaded_media:
        if uploaded_media.type == "image/gif" or uploaded_media.name.lower().endswith(".gif"):
            st.image(uploaded_media, caption="Yüklənmiş GIF", use_container_width=True)
        else:
            orig_img = Image.open(uploaded_media)
            st.image(orig_img, caption="Orijinal şəkil", use_container_width=True)
            fixed_img = beautify_image(orig_img, beauty_style)
            st.image(fixed_img, caption=f"Gözəlləşdirilmiş ({beauty_style})", use_container_width=True)
            buf = io.BytesIO()
            fixed_img.save(buf, format="PNG")
            st.download_button(
                label="⬇️ Gözəlləşdirilmiş Şəkli Yüklə",
                data=buf.getvalue(),
                file_name="gozellesdirilmis_sekil.png",
                mime="image/png",
                use_container_width=True
            )

    if st.button("🗑️ Yeni Söhbət", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.markdown('<div class="main-title">✨ Nova AI</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sub-title">Aktif tema: <b>{t["name"]}</b> — kənar emojilərə basaraq rəngi dəyişə bilərsən!</div>', unsafe_allow_html=True)

animated_jennie_character(
    st.session_state.jennie_quote,
    theme_accent=t["accent"],
    theme_soft=t["soft"],
    theme_border=t["border"],
    theme_text=t["text"]
)

if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "Salam aşko, balım, ciyərim! Kənardakı emojilərə basanda rəng mavi, pembe, mor və ya nane olur; GIF və şəkil də əlavə edə bilərsən. Seni gozduyurem asko. . ."
    }]

for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"], avatar="✨" if message["role"] == "assistant" else "💅"):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            if st.button("🔊 Cavabı Dinlə", key=f"speak_{idx}"):
                speak_ai_reply(message["content"], lang=speak_lang, rate=speech_rate, pitch=pitch_val, voice_hint=voice_hint_val)

voice_input_widget(lang=mic_lang, auto_send=auto_send_voice)

if prompt := st.chat_input("seni gozduyurem asko. . ."):
    if not api_key:
        st.warning("⚠️ Sol menyudan API açarını daxil et və ya `export GEMINI_API_KEY='...'` ilə əlavə et!")
        st.stop()

    st.session_state.api_key_saved = api_key
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="💅"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="✨"):
        try:
            client = genai.Client(api_key=api_key)
            history = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.messages[-6:]])

            photo_note = ""
            if uploaded_media:
                photo_note = f" İstifadəçi '{uploaded_media.name}' adlı şəkil/GIF yükləyib. Onu dəyərləndir və şən şəkildə cavab ver."

            full_prompt = (
                f"Sən şən, mizahsal, zarafatcıl və səmimi bir süni intellektsən. "
                f"Üslubun: {vibe_mode}, mizah səviyyəsi: {humor_level}/10. "
                "Danışarkən təbii və isti xitablardan ('aşko', 'balım', 'ciyərim') yerində və şən şəkildə istifadə edə bilərsən. "
                "Azərbaycan dilində axıcı danış və uzun mənasız hərf yığınları yazma.\n"
                f"{photo_note}\n\n"
                f"Əvvəlki söhbət:\n{history}\n\nYeni mesaj: {prompt}"
            )

            contents = [full_prompt]
            if uploaded_media and not uploaded_media.name.lower().endswith(".gif"):
                contents.append(Image.open(uploaded_media))

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=contents
            )
            st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
            if auto_speak:
                speak_ai_reply(response.text, lang=speak_lang, rate=speech_rate, pitch=pitch_val, voice_hint=voice_hint_val)
        except Exception as e:
            st.error(f"Xəta: {str(e)}")
st.markdown(
    '<div style="position:fixed; bottom:14px; right:18px; z-index:9999; font-size:13px; font-weight:600; opacity:0.9;">By; H.Mediss 🤍</div>',
    unsafe_allow_html=True,
)