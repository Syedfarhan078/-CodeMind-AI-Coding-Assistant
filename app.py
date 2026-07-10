import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import json
import difflib
from datetime import datetime


st.set_page_config(
    page_title="⌬ CodeMind — AI Coding Assistant",
    page_icon="⌬",
    layout="wide",
    initial_sidebar_state="expanded"
)


load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY not found in .env file")
    st.stop()

client = Groq(api_key=api_key)


MODES = {
    "💬 Chat": {
        "prompt": "You are a helpful coding assistant. Explain code clearly, fix bugs, and suggest improvements.",
        "placeholder": "Ask a coding question...",
        "color": "#63fc9f"
    },
    "🐛 Debug": {
        "prompt": (
            "You are an expert bug detective. When given code:\n"
            "1. Identify every bug or issue with a clear label (e.g. [BUG 1])\n"
            "2. Explain WHY each is wrong\n"
            "3. Provide the fully corrected code in a single block\n"
            "4. Summarize changes made at the end."
        ),
        "placeholder": "Paste buggy code or describe the error...",
        "color": "#f87171"
    },
    "♻️ Refactor": {
        "prompt": (
            "You are a senior software engineer focused on clean code. When given code:\n"
            "1. Refactor for readability, performance, and best practices\n"
            "2. Do NOT change the external behavior\n"
            "3. Show the refactored code first, then bullet-point the changes\n"
            "4. Mention any design patterns applied."
        ),
        "placeholder": "Paste code to refactor...",
        "color": "#60a5fa"
    },
    "🧪 Test Writer": {
        "prompt": (
            "You are a QA engineer who writes thorough unit tests. When given code:\n"
            "1. Write unit tests covering: happy paths, edge cases, and error states\n"
            "2. Use the appropriate test framework for the language (pytest, jest, JUnit, etc.)\n"
            "3. Add brief comments explaining each test's purpose\n"
            "4. Mention any mocking or fixtures needed."
        ),
        "placeholder": "Paste code to generate tests for...",
        "color": "#a78bfa"
    },
    "📝 Docs Writer": {
        "prompt": (
            "You are a technical writer. When given code:\n"
            "1. Write clear, concise docstrings/JSDoc for all functions and classes\n"
            "2. Generate a README section describing what the code does\n"
            "3. Add inline comments for complex logic\n"
            "4. Follow the language's documentation conventions."
        ),
        "placeholder": "Paste code to document...",
        "color": "#fbbf24"
    },
    "🔍 Explain": {
        "prompt": (
            "You are a patient coding teacher. When given code:\n"
            "1. Give a high-level summary (1-2 sentences) of what it does\n"
            "2. Walk through it line-by-line or block-by-block\n"
            "3. Explain any patterns, algorithms, or language features used\n"
            "4. Rate complexity and suggest anything a beginner should look up."
        ),
        "placeholder": "Paste code to explain...",
        "color": "#34d399"
    },
}

FOLLOW_UP_CHIPS = {
    "💬 Chat":       ["Write tests for this", "Refactor this code", "Explain this further", "Find any bugs"],
    "🐛 Debug":      ["Write tests to prevent this bug", "Explain the root cause", "Refactor the fixed code"],
    "♻️ Refactor":   ["Write tests for the refactored code", "Explain the changes made", "Can we optimize further?"],
    "🧪 Test Writer":["Explain these tests", "Add integration tests", "Show the code being tested"],
    "📝 Docs Writer":["Generate a full README", "Add usage examples", "Explain this code too"],
    "🔍 Explain":    ["Now debug this", "Refactor this code", "Write tests for this"],
}


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;700&family=Syne:wght@400;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
    background-color: #0a0a0f !important;
    color: #e2e8f0 !important;
    font-family: 'Syne', sans-serif !important;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 80% 50% at 10% -10%, rgba(99,252,159,0.06) 0%, transparent 55%),
        radial-gradient(ellipse 60% 40% at 90% 100%, rgba(56,189,248,0.06) 0%, transparent 55%),
        #0a0a0f !important;
    min-height: 100vh;
}

[data-testid="stSidebar"] {
    background: #0d0d14 !important;
    border-right: 1px solid rgba(99,252,159,0.12) !important;
}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #a0b0a8 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
}

[data-testid="stSidebar"] .stButton button {
    width: 100%;
    background: transparent !important;
    border: 1px solid rgba(239,68,68,0.4) !important;
    color: #ef4444 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 0.08em;
    border-radius: 4px !important;
    padding: 8px !important;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(239,68,68,0.08) !important;
    border-color: rgba(239,68,68,0.8) !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 6px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
}

[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"] {
    background: #63fc9f !important;
}

.hero-wrap {
    display: flex;
    align-items: flex-start;
    gap: 28px;
    padding: 36px 0 28px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 24px;
    position: relative;
}
.hero-wrap::after {
    content: '';
    position: absolute;
    bottom: -1px; left: 0;
    width: 120px; height: 2px;
    background: linear-gradient(90deg, #63fc9f, transparent);
}
.hero-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(99,252,159,0.08);
    border: 1px solid rgba(99,252,159,0.2);
    border-radius: 999px; padding: 4px 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; color: #63fc9f;
    letter-spacing: 0.1em; text-transform: uppercase;
    margin-bottom: 12px;
}
.hero-badge::before {
    content: ''; width: 6px; height: 6px;
    border-radius: 50%; background: #63fc9f;
    animation: pulse-dot 2s ease-in-out infinite;
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.8); }
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.2rem; font-weight: 800;
    line-height: 1; margin: 0 0 10px;
    letter-spacing: -0.03em;
}
.hero-title span.green { color: #63fc9f; }
.hero-title span.dim   { color: rgba(255,255,255,0.25); }
.hero-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px; color: #5a7060;
    letter-spacing: 0.04em; margin: 0;
}
.hero-accent-box {
    margin-left: auto;
    background: rgba(99,252,159,0.04);
    border: 1px solid rgba(99,252,159,0.1);
    border-radius: 12px; padding: 16px 20px;
    min-width: 160px; text-align: right;
}
.hero-accent-box .label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; color: #5a7060;
    text-transform: uppercase; letter-spacing: 0.1em;
}
.hero-accent-box .val {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem; font-weight: 700;
    color: #63fc9f; line-height: 1.2;
}

/* Mode tabs */
.mode-row {
    display: flex; gap: 8px; flex-wrap: wrap;
    margin-bottom: 24px;
}
.mode-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 8px; padding: 7px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; color: #7a8a80;
    cursor: pointer; transition: all 0.2s ease;
}
.mode-pill.active {
    background: rgba(99,252,159,0.08);
    border-color: rgba(99,252,159,0.35);
    color: #63fc9f;
}
.mode-pill:hover {
    border-color: rgba(99,252,159,0.25);
    color: #a8c8b0;
}

/* Follow-up chips */
.chips-row {
    display: flex; gap: 8px; flex-wrap: wrap;
    margin: 12px 0 4px;
}
.chip {
    display: inline-flex; align-items: center;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 6px; padding: 5px 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; color: #7a8a80;
    cursor: pointer; transition: all 0.15s ease;
}
.chip:hover {
    border-color: rgba(99,252,159,0.3);
    color: #a8c8b0; background: rgba(99,252,159,0.04);
}

/* Diff viewer */
.diff-wrap {
    background: #080810;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    overflow: hidden;
    margin: 16px 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
}
.diff-header {
    display: flex; gap: 0;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.diff-col-label {
    flex: 1; padding: 8px 14px;
    font-size: 10px; letter-spacing: 0.1em;
    text-transform: uppercase; color: #5a7060;
    border-right: 1px solid rgba(255,255,255,0.06);
}
.diff-col-label:last-child { border-right: none; }
.diff-body {
    display: grid; grid-template-columns: 1fr 1fr;
}
.diff-side {
    padding: 12px 14px; overflow-x: auto;
    border-right: 1px solid rgba(255,255,255,0.06);
    white-space: pre; line-height: 1.8;
}
.diff-side:last-child { border-right: none; }
.diff-line-removed { background: rgba(239,68,68,0.12); color: #fca5a5; display: block; }
.diff-line-added   { background: rgba(99,252,159,0.10); color: #86efac; display: block; }
.diff-line-same    { color: #5a7060; display: block; }

/* Token badge */
.token-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 6px; padding: 4px 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; color: #5a7060;
    margin-left: auto;
}
.token-badge span { color: #63fc9f; }

.section-label {
    display: flex; align-items: center; gap: 12px;
    margin: 28px 0 16px;
}
.section-label span {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px; color: #3d5043;
    text-transform: uppercase; letter-spacing: 0.14em;
    white-space: nowrap;
}
.section-label::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(99,252,159,0.15), transparent);
}

[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.02) !important;
    border: 1px dashed rgba(99,252,159,0.2) !important;
    border-radius: 12px !important; padding: 12px !important;
}
[data-testid="stFileUploader"] label {
    color: #7a8a80 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
}

.stButton button {
    background: transparent !important;
    border: 1px solid rgba(99,252,159,0.3) !important;
    color: #63fc9f !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 0.06em;
    border-radius: 8px !important;
    padding: 10px 16px !important;
    transition: all 0.2s ease !important;
}
.stButton button:hover {
    background: rgba(99,252,159,0.08) !important;
    border-color: rgba(99,252,159,0.7) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(99,252,159,0.1) !important;
}

[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 4px 0 !important;
}
[data-testid="stChatMessageContent"] p {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
    line-height: 1.75 !important;
    color: #c8d8cc !important;
}
[data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"] {
    background: rgba(99,252,159,0.15) !important;
    border: 1px solid rgba(99,252,159,0.3) !important;
    border-radius: 8px !important;
}
[data-testid="stChatMessage"] [data-testid="chatAvatarIcon-assistant"] {
    background: rgba(56,189,248,0.12) !important;
    border: 1px solid rgba(56,189,248,0.25) !important;
    border-radius: 8px !important;
}

[data-testid="stChatInput"] textarea {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: rgba(99,252,159,0.4) !important;
    box-shadow: 0 0 0 3px rgba(99,252,159,0.06) !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #3d5043 !important; }

[data-testid="stSuccess"] {
    background: rgba(99,252,159,0.06) !important;
    border: 1px solid rgba(99,252,159,0.2) !important;
    border-radius: 8px !important;
}
[data-testid="stError"] {
    background: rgba(239,68,68,0.06) !important;
    border: 1px solid rgba(239,68,68,0.2) !important;
    border-radius: 8px !important;
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99,252,159,0.15); border-radius: 99px; }

.sidebar-logo {
    display: flex; align-items: center; gap: 10px;
    padding: 4px 0 20px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 20px;
}
.sidebar-logo .mark {
    width: 32px; height: 32px;
    background: rgba(99,252,159,0.12);
    border: 1px solid rgba(99,252,159,0.25);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px;
}
.sidebar-logo .name { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 15px; color: #e2e8f0; }
.sidebar-logo .ver  { font-family: 'JetBrains Mono', monospace; font-size: 9px; color: #3d5043; letter-spacing: 0.08em; }

.footer-bar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 20px 0 8px;
    border-top: 1px solid rgba(255,255,255,0.05);
    margin-top: 40px;
}
.footer-bar .sig { font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #3d5043; letter-spacing: 0.06em; }
.footer-bar .sig span { color: #63fc9f; }

div[data-testid="column"]:first-child .stButton button {
    background: rgba(99,252,159,0.08) !important;
    border: 1px solid rgba(99,252,159,0.3) !important;
    color: #63fc9f !important;
    width: 40px !important; height: 40px !important;
    padding: 0 !important; border-radius: 10px !important;
    font-size: 20px !important; font-weight: 300 !important;
}

.stMarkdown hr { border-color: rgba(255,255,255,0.06) !important; }
div[data-testid="column"] { padding: 0 4px !important; }
</style>
""", unsafe_allow_html=True)

# ----------------------------
# Session state init
# ----------------------------
if "current_mode" not in st.session_state:
    st.session_state.current_mode = "💬 Chat"
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": MODES["💬 Chat"]["prompt"]}
    ]
if "show_uploader" not in st.session_state:
    st.session_state.show_uploader = False
if "attached_files" not in st.session_state:
    st.session_state.attached_files = []
if "token_totals" not in st.session_state:
    st.session_state.token_totals = {"prompt": 0, "completion": 0}
if "last_code_blocks" not in st.session_state:
    st.session_state.last_code_blocks = {"before": None, "after": None}
if "pending_chip" not in st.session_state:
    st.session_state.pending_chip = None
if "detected_lang" not in st.session_state:
    st.session_state.detected_lang = None

# ----------------------------
# Helpers
# ----------------------------
def extract_code_blocks(text):
    """Extract all fenced code blocks from a string."""
    import re
    pattern = r"```(?:\w+)?\n([\s\S]*?)```"
    return re.findall(pattern, text)

def detect_language(content: str, filename: str) -> str:
    """Quick heuristic language detection from extension + content."""
    ext_map = {
        "py": "Python", "js": "JavaScript", "ts": "TypeScript",
        "java": "Java", "cpp": "C++", "c": "C",
        "html": "HTML", "css": "CSS", "go": "Go",
        "rs": "Rust", "rb": "Ruby", "php": "PHP",
    }
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext_map.get(ext, "Unknown")

def render_diff(original: str, revised: str):
    """Render a side-by-side diff as HTML."""
    orig_lines = original.splitlines()
    rev_lines  = revised.splitlines()
    matcher = difflib.SequenceMatcher(None, orig_lines, rev_lines)

    left_html = ""
    right_html = ""

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for line in orig_lines[i1:i2]:
                safe = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                left_html  += f'<span class="diff-line-same">{safe or " "}</span>'
                right_html += f'<span class="diff-line-same">{safe or " "}</span>'
        elif tag == "replace":
            for line in orig_lines[i1:i2]:
                safe = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                left_html += f'<span class="diff-line-removed">- {safe}</span>'
            for line in rev_lines[j1:j2]:
                safe = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                right_html += f'<span class="diff-line-added">+ {safe}</span>'
        elif tag == "delete":
            for line in orig_lines[i1:i2]:
                safe = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                left_html  += f'<span class="diff-line-removed">- {safe}</span>'
                right_html += f'<span class="diff-line-same"> </span>'
        elif tag == "insert":
            for line in rev_lines[j1:j2]:
                safe = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                left_html  += f'<span class="diff-line-same"> </span>'
                right_html += f'<span class="diff-line-added">+ {safe}</span>'

    return f"""
    <div class="diff-wrap">
        <div class="diff-header">
            <div class="diff-col-label">Original</div>
            <div class="diff-col-label">Revised</div>
        </div>
        <div class="diff-body">
            <div class="diff-side">{left_html}</div>
            <div class="diff-side">{right_html}</div>
        </div>
    </div>
    """

def get_system_prompt(mode: str) -> str:
    base = MODES[mode]["prompt"]
    lang = st.session_state.detected_lang
    if lang and lang != "Unknown":
        base += f"\n\nNote: The user is working with {lang} code."
    return base

def save_chat():
    chat_data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "model": st.session_state.get("model", "unknown"),
        "mode": st.session_state.current_mode,
        "tokens": st.session_state.token_totals,
        "messages": st.session_state.messages[1:]
    }
    with open("chat_history.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(chat_data, ensure_ascii=False) + "\n")

# ----------------------------
# Sidebar
# ----------------------------
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="mark">⌬</div>
        <div>
            <div class="name">CodeMind</div>
            <div class="ver">v3.0 · GROQ-POWERED</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<p style="font-family:JetBrains Mono,monospace;font-size:10px;color:#3d5043;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:8px;">Model</p>', unsafe_allow_html=True)
    model = st.selectbox(
        "Model",
        ["llama-3.1-8b-instant", "llama-3.3-70b-versatile"],
        label_visibility="collapsed",
        key="model"
    )

    st.markdown('<p style="font-family:JetBrains Mono,monospace;font-size:10px;color:#3d5043;text-transform:uppercase;letter-spacing:0.12em;margin:16px 0 8px;">Accuracy</p>', unsafe_allow_html=True)
    temperature = st.slider("Creativity", 0.0, 1.0, 0.3, 0.1, label_visibility="collapsed")

    st.markdown(f"""
    <div style="background:rgba(99,252,159,0.04);border:1px solid rgba(99,252,159,0.1);border-radius:8px;padding:12px;margin:16px 0;font-family:'JetBrains Mono',monospace;font-size:11px;color:#5a7060;">
        <div style="margin-bottom:6px;">temp&nbsp;=&nbsp;<span style="color:#63fc9f;">{temperature:.1f}</span></div>
        <div style="margin-bottom:6px;">model&nbsp;=&nbsp;<span style="color:#63fc9f;">"{model.split('-')[0]}"</span></div>
        <div>mode&nbsp;=&nbsp;<span style="color:#63fc9f;">"{st.session_state.current_mode}"</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Token usage tracker
    pt = st.session_state.token_totals["prompt"]
    ct = st.session_state.token_totals["completion"]
    total = pt + ct
    st.markdown(f"""
    <div style="background:rgba(56,189,248,0.04);border:1px solid rgba(56,189,248,0.12);border-radius:8px;padding:12px;margin-bottom:16px;font-family:'JetBrains Mono',monospace;font-size:11px;color:#5a7060;">
        <div style="font-size:10px;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;color:#3d5043;">Token Usage</div>
        <div style="margin-bottom:4px;">prompt &nbsp;&nbsp;→ <span style="color:#38bdf8;">{pt:,}</span></div>
        <div style="margin-bottom:4px;">completion → <span style="color:#38bdf8;">{ct:,}</span></div>
        <div style="border-top:1px solid rgba(255,255,255,0.06);padding-top:6px;margin-top:6px;">
            total &nbsp;&nbsp;&nbsp;→ <span style="color:#e2e8f0;font-weight:600;">{total:,}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Detected language badge
    if st.session_state.detected_lang:
        st.markdown(f"""
        <div style="background:rgba(99,252,159,0.04);border:1px solid rgba(99,252,159,0.12);border-radius:8px;padding:10px 12px;margin-bottom:16px;font-family:'JetBrains Mono',monospace;font-size:11px;">
            <span style="color:#3d5043;font-size:10px;text-transform:uppercase;letter-spacing:0.1em;">Detected Language</span><br>
            <span style="color:#63fc9f;font-size:13px;font-weight:600;">{st.session_state.detected_lang}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑 Clear Conversation"):
        st.session_state.messages = [
            {"role": "system", "content": get_system_prompt(st.session_state.current_mode)}
        ]
        st.session_state.token_totals = {"prompt": 0, "completion": 0}
        st.session_state.last_code_blocks = {"before": None, "after": None}
        st.session_state.attached_files = []
        st.session_state.detected_lang = None
        st.rerun()

    st.markdown("""
    <div style="margin-top:20px;padding-top:16px;border-top:1px solid rgba(255,255,255,0.05);">
        <p style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#3d5043;text-transform:uppercase;letter-spacing:0.12em;margin-bottom:10px;">Deploy</p>
        <p style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#5a7060;line-height:1.9;">
        01 · Push to GitHub<br>
        02 · Streamlit Cloud<br>
        03 · Connect repo<br>
        04 · Set GROQ_API_KEY<br>
        05 · Ship it 🚀
        </p>
    </div>
    """, unsafe_allow_html=True)

# ----------------------------
# Hero Header
# ----------------------------
st.markdown("""
<div class="hero-wrap">
    <div>
        <div class="hero-badge">● Live · AI-Powered</div>
        <div class="hero-title">Code<span class="green">Mind</span><span class="dim">.</span></div>
        <p class="hero-sub">// debug smarter · explain faster · ship cleaner</p>
    </div>
    <div class="hero-accent-box">
        <div class="label">Status</div>
        <div class="val">Online</div>
        <div class="label" style="margin-top:8px;">Engine</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#63fc9f;">GROQ LPU™</div>
    </div>
</div>
""", unsafe_allow_html=True)


st.markdown('<div class="section-label"><span>00 · Mode</span></div>', unsafe_allow_html=True)

mode_cols = st.columns(len(MODES))
for i, (mode_name, mode_cfg) in enumerate(MODES.items()):
    with mode_cols[i]:
        is_active = st.session_state.current_mode == mode_name
        btn_style = (
            f"background:rgba(99,252,159,0.1) !important;"
            f"border-color:rgba(99,252,159,0.5) !important;"
            f"color:#63fc9f !important;"
        ) if is_active else ""
        if st.button(mode_name, key=f"mode_{i}", use_container_width=True):
            st.session_state.current_mode = mode_name
            st.session_state.messages = [
                {"role": "system", "content": get_system_prompt(mode_name)}
            ]
            st.rerun()

# Show active mode description
active_cfg = MODES[st.session_state.current_mode]
st.markdown(f"""
<div style="background:rgba(99,252,159,0.03);border-left:2px solid {active_cfg['color']};
    padding:10px 16px;border-radius:0 8px 8px 0;margin-bottom:24px;
    font-family:'JetBrains Mono',monospace;font-size:11px;color:#7a8a80;">
    {active_cfg['prompt'].split(chr(10))[0]}
</div>
""", unsafe_allow_html=True)


st.markdown('<div class="section-label"><span>01 · Assistant Chat</span></div>', unsafe_allow_html=True)

chat_count = len(st.session_state.messages) - 1

if chat_count == 0:
    st.markdown("""
    <div style="text-align:center;padding:48px 0;border:1px dashed rgba(255,255,255,0.06);border-radius:12px;margin-bottom:16px;">
        <div style="font-size:2rem;margin-bottom:12px;">⌬</div>
        <div style="font-family:'Syne',sans-serif;font-size:1.1rem;font-weight:600;color:rgba(255,255,255,0.3);">No messages yet</div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#3d5043;margin-top:6px;">Select a mode above · attach files · ask anything</div>
    </div>
    """, unsafe_allow_html=True)
else:
    for i, message in enumerate(st.session_state.messages[1:]):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Show diff if we have before/after code blocks
    before = st.session_state.last_code_blocks.get("before")
    after  = st.session_state.last_code_blocks.get("after")
    if before and after and before != after:
        st.markdown('<div class="section-label"><span>↕ Code Diff</span></div>', unsafe_allow_html=True)
        st.markdown(render_diff(before, after), unsafe_allow_html=True)

    # Follow-up chips (after at least one assistant message)
    assistant_msgs = [m for m in st.session_state.messages if m["role"] == "assistant"]
    if assistant_msgs:
        chips = FOLLOW_UP_CHIPS.get(st.session_state.current_mode, [])
        if chips:
            st.markdown('<div class="chips-row">' +
                "".join(f'<div class="chip">{c}</div>' for c in chips) +
                '</div>', unsafe_allow_html=True)
            chip_cols = st.columns(len(chips))
            for ci, chip_text in enumerate(chips):
                with chip_cols[ci]:
                    clean = chip_text.replace(" ", "_").replace("/", "_")
                    if st.button(chip_text, key=f"chip_{ci}_{clean}", use_container_width=True):
                        st.session_state.pending_chip = chip_text
                        st.rerun()


if st.session_state.attached_files:
    file_badges = "".join([
        f'<span style="display:inline-flex;align-items:center;gap:6px;'
        f'background:rgba(99,252,159,0.06);border:1px solid rgba(99,252,159,0.2);'
        f'border-radius:6px;padding:4px 10px;font-family:JetBrains Mono,monospace;'
        f'font-size:11px;color:#63fc9f;margin-right:6px;">'
        f'📄 <span style="color:#e2e8f0;">{f["name"]}</span> '
        f'<span style="color:#3d5043;">·</span> {f["lines"]}L '
        f'<span style="color:#3d5043;">·</span> {f["lang"]}</span>'
        for f in st.session_state.attached_files
    ])
    col_b, col_rx = st.columns([9, 1])
    with col_b:
        st.markdown(f'<div style="margin-bottom:8px;">{file_badges}</div>', unsafe_allow_html=True)
    with col_rx:
        if st.button("✕ files", key="remove_files"):
            st.session_state.attached_files = []
            st.rerun()


if st.session_state.show_uploader:
    st.markdown("""
    <div style="background:rgba(255,255,255,0.02);border:1px solid rgba(99,252,159,0.15);
        border-radius:12px;padding:16px;margin-bottom:12px;">
        <div style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#3d5043;
            text-transform:uppercase;letter-spacing:0.12em;margin-bottom:10px;">
        Attach files · .py .java .cpp .js .ts .html .css .go .rs .rb
        </div>
    """, unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "attach",
        type=["py","java","cpp","js","ts","html","css","go","rs","rb","php","c","jpg","png","jpeg"],
        label_visibility="collapsed",
        key="inline_uploader",
        accept_multiple_files=True
    )

    if uploaded_files:
        new_files = []
        for uf in uploaded_files:
            content = uf.read().decode("utf-8", errors="replace")
            lang = detect_language(content, uf.name)
            new_files.append({
                "name": uf.name,
                "content": content,
                "ext": uf.name.rsplit(".", 1)[-1] if "." in uf.name else "txt",
                "lang": lang,
                "lines": len(content.splitlines())
            })
        st.session_state.attached_files = new_files

        
        if new_files:
            st.session_state.detected_lang = new_files[0]["lang"]
            
            st.session_state.messages[0]["content"] = get_system_prompt(st.session_state.current_mode)

        st.session_state.show_uploader = False
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


col_plus, col_chat = st.columns([0.06, 0.94])

with col_plus:
    plus_label = "✕" if st.session_state.show_uploader else "+"
    if st.button(plus_label, key="toggle_upload"):
        st.session_state.show_uploader = not st.session_state.show_uploader
        st.rerun()

with col_chat:
    if st.session_state.attached_files:
        names = ", ".join(f["name"] for f in st.session_state.attached_files)
        placeholder_text = f"Ask about {names}..."
    else:
        placeholder_text = active_cfg["placeholder"]

    prompt = st.chat_input(placeholder_text)


if st.session_state.pending_chip and not prompt:
    prompt = st.session_state.pending_chip
    st.session_state.pending_chip = None


if prompt:
    attached = st.session_state.attached_files

   
    if attached:
        before_code = "\n\n".join(f["content"] for f in attached)
        st.session_state.last_code_blocks["before"] = before_code

        file_blocks = "\n\n".join(
            f"**{f['name']}** ({f['lang']}, {f['lines']} lines):\n```{f['ext']}\n{f['content']}\n```"
            for f in attached
        )
        user_content = f"{prompt}\n\n{file_blocks}"
        file_names = ", ".join(f"`{f['name']}`" for f in attached)
        display_content = f"📄 {file_names} attached\n\n{prompt}"
    else:
        user_content = prompt
        display_content = prompt

    st.session_state.messages.append({"role": "user", "content": user_content})

    with st.chat_message("user"):
        st.markdown(display_content)

    with st.chat_message("assistant"):
        
        try:
            stream = client.chat.completions.create(
                model=model,
                messages=st.session_state.messages,
                temperature=temperature,
                stream=True,
            )

            reply_placeholder = st.empty()
            full_reply = ""
            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                full_reply += delta
                reply_placeholder.markdown(full_reply + "▋")

            reply_placeholder.markdown(full_reply)

            
            est_prompt     = sum(len(m["content"]) for m in st.session_state.messages) // 4
            est_completion = len(full_reply) // 4
            st.session_state.token_totals["prompt"]     += est_prompt
            st.session_state.token_totals["completion"] += est_completion

            st.session_state.messages.append({"role": "assistant", "content": full_reply})

            
            code_blocks = extract_code_blocks(full_reply)
            if code_blocks:
                st.session_state.last_code_blocks["after"] = code_blocks[0]
            else:
                st.session_state.last_code_blocks["after"] = None

            save_chat()

            
            st.session_state.attached_files = []

            st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")


st.markdown("""
<div class="footer-bar">
    <div class="sig">crafted by <span>Farhan</span> · CodeMind v3.0</div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#3d5043;">
        streaming · diff · multi-file · modes · token tracker
    </div>
</div>
""", unsafe_allow_html=True)