import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
import re
import os
from dotenv import load_dotenv
load_dotenv()
from agent.core import create_agent
from agent.memory import get_memory

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="BudgetMind AI",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Dark Navy Theme CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --navy-950: #050d1a;
    --navy-900: #0a1628;
    --navy-800: #0f2044;
    --navy-700: #162d5e;
    --navy-600: #1e3a78;
    --accent-cyan: #00d4ff;
    --accent-emerald: #00e5a0;
    --accent-gold: #ffd166;
    --accent-coral: #ff6b6b;
    --text-primary: #e8f0fe;
    --text-secondary: #b8cfe8;
    --text-muted: #7a9cc0;
    --border: rgba(0, 212, 255, 0.25);
    --card-bg: rgba(15, 32, 68, 0.8);
    --glass: rgba(22, 45, 94, 0.5);
}

/* ── Base ── */
html, body, .stApp {
    font-family: 'Space Grotesk', sans-serif !important;
    background-color: var(--navy-950) !important;
    color: var(--text-primary) !important;
}
.stApp {
    background: radial-gradient(ellipse at 20% 10%, rgba(0,212,255,0.06) 0%, transparent 50%),
                radial-gradient(ellipse at 80% 80%, rgba(0,229,160,0.05) 0%, transparent 50%),
                var(--navy-950) !important;
    min-height: 100vh;
}

/* ── All text globally visible ── */
p, span, li, label, h1, h2, h3, h4, h5, h6, strong, em, b, i, u,
.stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li,
.stText, [class*="stMarkdown"] { color: #e8f0fe !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--navy-900) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: #e8f0fe !important; }
[data-testid="stSidebar"] label { color: #b8cfe8 !important; font-weight: 600 !important; font-size: 0.85rem !important; }
[data-testid="stSidebar"] p { color: #b8cfe8 !important; }
[data-testid="stSidebar"] small { color: #7a9cc0 !important; }

/* ── Number inputs ── */
div[data-baseweb="input"], div[data-baseweb="base-input"],
[data-testid="stNumberInput"] > div > div {
    background-color: #0f2044 !important;
    border: 1px solid rgba(0,212,255,0.35) !important;
    border-radius: 8px !important;
}
div[data-baseweb="input"] input, div[data-baseweb="base-input"] input,
input[type="number"], input[type="text"] {
    background-color: #0f2044 !important;
    color: #e8f0fe !important;
    caret-color: #00d4ff !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
}
input::placeholder { color: #5a7a9a !important; }
[data-testid="stNumberInput"] button {
    background-color: #162d5e !important;
    color: #e8f0fe !important;
    border: 1px solid rgba(0,212,255,0.25) !important;
}

/* ── Streamlit labels ── */
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] p,
.stNumberInput label, .stTextInput label, .stSelectbox label {
    color: #b8cfe8 !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
}

[data-testid="stTooltipIcon"] { color: #7a9cc0 !important; }

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: var(--glass) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    margin-bottom: 0.75rem !important;
    backdrop-filter: blur(8px) !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] em,
[data-testid="stChatMessage"] code { color: #e8f0fe !important; }
[data-testid="stChatMessage"] code {
    background: rgba(0,212,255,0.1) !important;
    border-radius: 4px !important;
    padding: 1px 5px !important;
}

/* ── Chat input box ── */
[data-testid="stChatInput"],
[data-testid="stChatInputContainer"] textarea,
textarea[data-testid="stChatInput"],
.stChatInput textarea,
textarea {
    background: #0f2044 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid rgba(0,212,255,0.35) !important;
    border-radius: 12px !important;
    caret-color: #00d4ff !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.92rem !important;
    outline: none !important;
    box-shadow: none !important;
}
[data-testid="stChatInput"]:focus,
[data-testid="stChatInputContainer"] textarea:focus {
    border-color: rgba(0,212,255,0.7) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}
textarea::placeholder { color: #6a8aaa !important; -webkit-text-fill-color: #6a8aaa !important; }
textarea:not(:placeholder-shown) { color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; }

*:focus, *:focus-visible, *:focus-within {
    outline: none !important;
    box-shadow: none !important;
}
[data-baseweb="base-input"]:focus-within {
    border-color: rgba(0,212,255,0.6) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}

[data-testid="stChatInputContainer"] {
    background: #0a1628 !important;
    border-top: 1px solid rgba(0,212,255,0.2) !important;
    padding: 1rem !important;
}

/* ── Chat send button ── */
[data-testid="stChatInputContainer"] button {
    background: linear-gradient(135deg, #162d5e, #1e3a78) !important;
    border: 1px solid rgba(0,212,255,0.4) !important;
    color: #00d4ff !important;
    border-radius: 8px !important;
}
[data-testid="stChatInputContainer"] button:hover {
    background: rgba(0,212,255,0.2) !important;
    border-color: #00d4ff !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #162d5e, #1e3a78) !important;
    border: 1px solid rgba(0,212,255,0.3) !important;
    color: #e8f0fe !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
    padding: 0.5rem 1rem !important;
}
.stButton > button:hover {
    border-color: #00d4ff !important;
    box-shadow: 0 0 16px rgba(0,212,255,0.25) !important;
    transform: translateY(-1px) !important;
    color: #00d4ff !important;
}
.stButton > button p { color: #e8f0fe !important; }
.stButton > button:hover p { color: #00d4ff !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #0a1628 !important;
    border-radius: 10px !important;
    border: 1px solid rgba(0,212,255,0.2) !important;
    padding: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    color: #b8cfe8 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
}
.stTabs [data-baseweb="tab"] p { color: #b8cfe8 !important; }
.stTabs [aria-selected="true"] {
    background: #162d5e !important;
    color: #00d4ff !important;
}
.stTabs [aria-selected="true"] p { color: #00d4ff !important; }

/* ── Info / warning / error boxes ── */
[data-testid="stAlert"] { border-radius: 10px !important; }
[data-testid="stAlert"] p { color: #e8f0fe !important; }
.stInfo { background: rgba(0,212,255,0.08) !important; border: 1px solid rgba(0,212,255,0.3) !important; }
.stSuccess { background: rgba(0,229,160,0.08) !important; border: 1px solid rgba(0,229,160,0.3) !important; }
.stWarning { background: rgba(255,209,102,0.08) !important; border: 1px solid rgba(255,209,102,0.3) !important; }
.stError { background: rgba(255,107,107,0.08) !important; border: 1px solid rgba(255,107,107,0.3) !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: var(--card-bg) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary p { color: #b8cfe8 !important; font-weight: 600 !important; }

/* ── Spinner ── */
[data-testid="stSpinner"] p { color: #b8cfe8 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0a1628; }
::-webkit-scrollbar-thumb { background: #162d5e; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #00d4ff; }

hr { border-color: rgba(0,212,255,0.15) !important; }

/* ── Custom components ── */
.brand-header {
    display: flex; align-items: center; gap: 12px;
    padding: 1rem 0 1.5rem;
    border-bottom: 1px solid rgba(0,212,255,0.2);
    margin-bottom: 1.5rem;
}
.brand-logo { font-size: 2rem; filter: drop-shadow(0 0 12px rgba(0,212,255,0.6)); }
.brand-title {
    font-size: 1.5rem; font-weight: 700;
    background: linear-gradient(135deg, #00d4ff, #00e5a0);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.brand-sub {
    font-size: 0.72rem; color: #7a9cc0 !important;
    letter-spacing: 0.12em; text-transform: uppercase; font-weight: 500;
}
.metric-row {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 1.5rem;
}
.metric-card {
    background: rgba(15,32,68,0.8);
    border: 1px solid rgba(0,212,255,0.2);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    backdrop-filter: blur(10px);
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: rgba(0,212,255,0.5); }
.metric-icon { font-size: 1.4rem; margin-bottom: 0.3rem; }
.metric-label {
    font-size: 0.7rem; color: #7a9cc0 !important;
    text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700;
}
.metric-value {
    font-size: 1.4rem; font-weight: 700;
    color: #00d4ff !important;
    font-family: 'JetBrains Mono', monospace;
}
.metric-delta { font-size: 0.75rem; color: #00e5a0 !important; margin-top: 2px; }

.section-header {
    font-size: 0.7rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.15em; color: #7a9cc0 !important;
    margin: 1.2rem 0 0.6rem; padding-left: 2px;
}
.status-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,229,160,0.12);
    border: 1px solid rgba(0,229,160,0.4);
    color: #00e5a0 !important;
    border-radius: 20px; padding: 3px 10px;
    font-size: 0.75rem; font-weight: 700;
}
.status-dot {
    width: 6px; height: 6px; background: #00e5a0; border-radius: 50%;
    animation: pulse 1.8s ease-in-out infinite;
}
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

.tip-card {
    background: linear-gradient(135deg, rgba(255,209,102,0.1), rgba(255,107,107,0.06));
    border: 1px solid rgba(255,209,102,0.3);
    border-radius: 10px;
    padding: 0.8rem 1rem; margin: 0.5rem 0;
    font-size: 0.83rem; color: #b8cfe8 !important;
}
.tip-card strong { color: #ffd166 !important; }

/* ── Memory badge ── */
.memory-badge {
    display: inline-flex; align-items: center; gap: 5px;
    background: rgba(0,212,255,0.08);
    border: 1px solid rgba(0,212,255,0.25);
    color: #00d4ff !important;
    border-radius: 20px; padding: 3px 10px;
    font-size: 0.72rem; font-weight: 600;
    margin-top: 6px;
}
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "memory" not in st.session_state:
    st.session_state.memory = get_memory()          # ConversationMemory instance
if "agent" not in st.session_state:
    st.session_state.agent = None
if "total_income" not in st.session_state:
    st.session_state.total_income = 0.0
if "monthly_savings" not in st.session_state:
    st.session_state.monthly_savings = 0.0
if "pie_charts" not in st.session_state:
    st.session_state.pie_charts = []


# ── Helper: extract pie chart JSON ───────────────────────────────────────────
def extract_pie_data(text: str):
    # ── Try 1: wrapped ```json block (preferred) ──
    pattern = r"```json\s*(\{.*?\"pie_chart\".*?\})\s*```"
    match = re.search(pattern, text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(1))
            pc = data.get("pie_chart")
            if pc:
                return pc
        except Exception:
            pass

    # ── Try 2: raw JSON without code fences (model skipped formatting) ──
    pattern2 = r'\{\s*"pie_chart"\s*:\s*\{.*?\}\s*\}'
    match2 = re.search(pattern2, text, re.DOTALL)
    if match2:
        try:
            data = json.loads(match2.group(0))
            pc = data.get("pie_chart")
            if pc:
                return pc
        except Exception:
            pass

    # ── Try 3: inline pie_chart key without outer wrapper ──
    pattern3 = r'"pie_chart"\s*:\s*(\{[^{}]*"labels"\s*:\s*\[.*?\]\s*,\s*"values"\s*:\s*\[.*?\][^{}]*\})'
    match3 = re.search(pattern3, text, re.DOTALL)
    if match3:
        try:
            pc = json.loads(match3.group(1))
            if pc.get("labels") and pc.get("values"):
                return pc
        except Exception:
            pass

    return None


def strip_json_block(text: str) -> str:
    """
    Remove ONLY the pie_chart JSON from the response text.
    Handles all formats the model might produce.
    """
    # Format 1: ```json { "pie_chart": ... } ```
    text = re.sub(r"```json\s*\{[\s\S]*?\"pie_chart\"[\s\S]*?\}\s*```", "", text)
    # Format 2: raw { "pie_chart": { ... } } without fences
    text = re.sub(r"\{\s*\"pie_chart\"\s*:[\s\S]*?\}\s*\}", "", text)
    # Format 3: leftover ``` fences
    text = re.sub(r"```[\s]*$", "", text, flags=re.MULTILINE)
    return text.strip()


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="brand-header">
        <div class="brand-logo">💰</div>
        <div>
            <div class="brand-title">BudgetMind AI</div>
            <div class="brand-sub">Personal Finance Advisor</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="status-badge"><div class="status-dot"></div>Agent Online</div>', unsafe_allow_html=True)

    # ── Memory indicator ──────────────────────────────────────────────────────
    mem = st.session_state.memory
    profile = mem.user_profile
    profile_items = []
    if profile.get("name"):
        profile_items.append(f"👤 {profile['name']}")
    if profile.get("income"):
        profile_items.append(f"💵 {profile['income']:,.0f}")
    if profile.get("savings"):
        profile_items.append(f"🏦 {profile['savings']:,.0f}")
    if profile_items:
        summary = " · ".join(profile_items)
        st.markdown(f'<div class="memory-badge">🧠 Memory: {summary}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">💼 Your Finances</div>', unsafe_allow_html=True)

    income = st.number_input(
        "💵 Monthly Income",
        min_value=0.0, step=1000.0,
        value=st.session_state.total_income,
        format="%.2f",
        help="Enter your total monthly take-home income"
    )
    st.session_state.total_income = income

    # ── Sync income into memory profile ──────────────────────────────────────
    if income > 0:
        st.session_state.memory.user_profile["income"] = income

    savings = st.number_input(
        "🏦 Monthly Savings",
        min_value=0.0, step=500.0,
        value=st.session_state.monthly_savings,
        format="%.2f",
        help="How much you save every month"
    )
    st.session_state.monthly_savings = savings

    # ── Sync savings into memory profile ─────────────────────────────────────
    if savings > 0:
        st.session_state.memory.user_profile["savings"] = savings

    if income > 0:
        expenses = income - savings
        savings_pct = (savings / income * 100) if income > 0 else 0
        st.markdown(f"""
        <div style="margin-top:0.8rem; padding:0.8rem; background:rgba(0,229,160,0.07);
             border:1px solid rgba(0,229,160,0.2); border-radius:10px; font-size:0.82rem;">
            <div style="color:#8fa8d0; margin-bottom:4px;">📊 Quick Snapshot</div>
            <div>💸 Monthly Expenses: <strong style="color:#ff6b6b;">Rs. {expenses:,.0f}</strong></div>
            <div>📈 Savings Rate: <strong style="color:#00e5a0;">{savings_pct:.1f}%</strong></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="section-header">⚡ Quick Actions</div>', unsafe_allow_html=True)

    if st.button("📊 Analyse My Budget", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "Please analyse my budget and give me a detailed breakdown with insights and recommendations."
        })
        st.rerun()

    if st.button("💡 Top Savings Tips", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "Give me the top 5 personalised savings tips based on my income and savings."
        })
        st.rerun()

    if st.button("📈 Investment Advice", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "Based on my income and savings, what investment options should I consider?"
        })
        st.rerun()

    if st.button("✈️ Plan a Trip", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "I want to plan a trip. Help me figure out how much I can afford and create a budget breakdown."
        })
        st.rerun()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pie_charts = []
        st.session_state.memory = get_memory()      # reset memory
        st.session_state.agent = None               # recreate agent with fresh memory
        st.rerun()

    st.markdown("---")
    st.markdown("""
    <div class="tip-card">
        <strong>💡 Pro tip:</strong> Tell me your income and savings, then ask about any financial goal —
        trips, emergency funds, investments — and I'll build a personalised plan with visuals!
    </div>
    """, unsafe_allow_html=True)

    # ── Memory debug expander ────────────────────────────────────────────────
    with st.expander("🧠 Memory Debug", expanded=False):
        profile = st.session_state.memory.user_profile
        turns = len(st.session_state.memory.history) // 2
        # Render as black text on dark background
        rows = ""
        for k, v in profile.items():
            # Handle each type properly
            if isinstance(v, list):
                val = "<br>".join([f"🎯 {g[:50]}" for g in v]) if v else "—"
            elif isinstance(v, float) and v:
                val = f"{v:,.0f}"
            elif v:
                val = str(v)
            else:
                val = "—"
            rows += f'<tr><td style="color:#7a9cc0;padding:6px 10px 6px 0;font-size:0.8rem;font-weight:600;border-bottom:1px solid rgba(0,212,255,0.08);vertical-align:top;">{k}</td><td style="color:#e8f0fe;padding:6px 0;font-size:0.8rem;font-weight:700;border-bottom:1px solid rgba(0,212,255,0.08);">{val}</td></tr>'
        st.markdown(f"""
        <div style="background:#050d1a;border:1px solid rgba(0,212,255,0.2);border-radius:8px;padding:10px 14px;margin-bottom:6px;">
            <table style="width:100%;border-collapse:collapse;">
                {rows}
            </table>
        </div>
        <div style="font-size:0.75rem;color:#7a9cc0;">Stored turns: {turns}</div>
        """, unsafe_allow_html=True)


# ── Main Content ──────────────────────────────────────────────────────────────
col_main, col_dash = st.columns([3, 2])

# ── Chat Panel ────────────────────────────────────────────────────────────────
with col_main:
    st.markdown("""
    <div style="padding: 0.5rem 0 1rem;">
        <h1 style="font-size:1.8rem; font-weight:700; margin:0;
            background: linear-gradient(135deg, #00d4ff, #00e5a0);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
            💬 Chat with BudgetMind
        </h1>
        <p style="color: #8fa8d0; font-size:0.85rem; margin-top:4px;">
            Enter your income &amp; savings in the sidebar, then ask me anything!
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Empty state ──
    if not st.session_state.messages:
        st.markdown("""
        <div style="text-align:center; padding: 3rem 1rem; color: #4a6080;">
            <div style="font-size:3rem; margin-bottom:1rem;">🤖</div>
            <div style="font-size:1rem; color:#8fa8d0; margin-bottom:0.5rem;">Hello! I'm BudgetMind AI</div>
            <div style="font-size:0.82rem;">Enter your monthly income and savings in the sidebar,<br>then ask me anything about your finances!</div>
            <div style="margin-top:1.5rem; display:flex; gap:8px; justify-content:center; flex-wrap:wrap;">
                <span style="background:rgba(0,212,255,0.08); border:1px solid rgba(0,212,255,0.2);
                    border-radius:20px; padding:5px 14px; font-size:0.78rem; color:#00d4ff;">✈️ Plan a trip budget</span>
                <span style="background:rgba(0,229,160,0.08); border:1px solid rgba(0,229,160,0.2);
                    border-radius:20px; padding:5px 14px; font-size:0.78rem; color:#00e5a0;">📊 Analyse my budget</span>
                <span style="background:rgba(255,209,102,0.08); border:1px solid rgba(255,209,102,0.2);
                    border-radius:20px; padding:5px 14px; font-size:0.78rem; color:#ffd166;">🎯 Help me save more</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Chat history ──
    for i, msg in enumerate(st.session_state.messages):
        icon = "🧑‍💼" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=icon):
            if msg["role"] == "assistant":
                # Show explanation text FIRST (strip only the raw JSON block)
                display_text = strip_json_block(msg["content"])
                if display_text:
                    st.markdown(display_text)
                else:
                    # Fallback: show raw content if stripping removed everything
                    st.markdown(msg["content"])
            else:
                st.markdown(msg["content"])

            if msg["role"] == "assistant" and msg.get("pie_chart"):
                pc = msg["pie_chart"]
                fig = px.pie(
                    names=pc["labels"], values=pc["values"],
                    title=pc.get("title", "Expense Breakdown"),
                    color_discrete_sequence=["#00d4ff","#00e5a0","#ffd166","#ff6b6b","#a78bfa","#f97316","#34d399","#60a5fa"],
                    hole=0.4
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#ffffff", family="Space Grotesk", size=13),
                    legend=dict(
                        font=dict(color="#ffffff", size=13),
                        bgcolor="rgba(15,32,68,0.6)",
                        bordercolor="rgba(0,212,255,0.3)",
                        borderwidth=1
                    ),
                    margin=dict(t=50, b=20, l=10, r=10),
                    title_font=dict(color="#00d4ff", size=15)
                )
                fig.update_traces(
                    textfont=dict(color="#ffffff", size=13),
                    insidetextfont=dict(color="#ffffff", size=13),
                    outsidetextfont=dict(color="#ffffff", size=13)
                )
                st.plotly_chart(fig, use_container_width=True, key=f"chat_pie_{i}")

    # ── Chat input ──
    prompt = st.chat_input("💬 Ask about budgeting, savings, trip planning...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        # ── Extract profile from the RAW user message immediately ─────────────
        # This must happen here (before agent inject) so memory gets clean text
        st.session_state.memory.add_user(prompt)

        # ── Build agent (once per session, carries memory with it) ───────────
        if st.session_state.agent is None:
            try:
                with st.spinner("🔧 Initialising AI agent..."):
                    st.session_state.agent = create_agent(memory=st.session_state.memory)
            except ValueError as ve:
                st.session_state.messages.append({"role": "assistant", "content": f"⚠️ {ve}"})
                st.rerun()

        if st.session_state.agent is not None:
            agent = st.session_state.agent
            income_val  = st.session_state.total_income
            savings_val = st.session_state.monthly_savings
            expenses_val = income_val - savings_val

            # ── Financial context injected into every message ─────────────────
            context = ""
            if income_val > 0:
                context += f"\n[User monthly income: {income_val:,.2f}]"
            if savings_val > 0:
                context += f"\n[User monthly savings: {savings_val:,.2f}]"
            if income_val > 0:
                context += f"\n[User monthly expenses (income - savings): {expenses_val:,.2f}]"

            # ── Pie chart instruction ─────────────────────────────────────────
            pie_instruction = (
                "\n\nSTEP 1: Write a full, detailed explanation of the budget or plan in plain text. "
                "Include insights, tips, and a breakdown in words. This is required — do not skip it. "
                "\n\nSTEP 2: After your full explanation, if this involves a trip, spending plan, or budget breakdown, "
                "append ONLY this JSON block at the very end (after all your text):\n"
                "```json\n"
                "{\"pie_chart\": {\"title\": \"Budget Breakdown\", \"labels\": [\"Category1\", \"Category2\"], \"values\": [1000, 2000]}}\n"
                "```\n"
                "RULES FOR THE JSON: "
                "Use triple backticks with 'json' tag. "
                "Outer key must be 'pie_chart'. "
                "labels = list of strings, values = list of plain numbers. "
                "Do NOT put the JSON before or inside your explanation — ONLY at the very end."
            )

            full_prompt = (context + pie_instruction + "\n\nUser: " + prompt).strip() if context else prompt + pie_instruction

            with st.spinner("🧠 Thinking..."):
                try:
                    result = agent.invoke({"input": full_prompt})
                    response = result.get("output", "I couldn't generate a response. Please try again.")
                except Exception as e:
                    response = f"⚠️ Agent error: {str(e)}\n\nTry rephrasing your question."

            # ── Extract pie chart if present ──────────────────────────────────
            pie_data = extract_pie_data(response)
            msg_entry = {"role": "assistant", "content": response}
            if pie_data:
                msg_entry["pie_chart"] = pie_data
                st.session_state.pie_charts.append(pie_data)

            st.session_state.messages.append(msg_entry)
            st.rerun()


# ── Dashboard Panel ───────────────────────────────────────────────────────────
with col_dash:
    st.markdown("""
    <div style="padding: 0.5rem 0 1rem;">
        <h2 style="font-size:1.3rem; font-weight:700; margin:0; color:#e8f0fe;">
            📊 Financial Dashboard
        </h2>
        <p style="color:#8fa8d0; font-size:0.82rem; margin-top:4px;">Live overview of your finances</p>
    </div>
    """, unsafe_allow_html=True)

    income = st.session_state.total_income
    savings = st.session_state.monthly_savings
    expenses = max(income - savings, 0)
    savings_pct = (savings / income * 100) if income > 0 else 0

    # ── Metric cards ──
    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-card">
            <div class="metric-icon">💵</div>
            <div class="metric-label">Income</div>
            <div class="metric-value">{income:,.0f}</div>
            <div class="metric-delta">Monthly</div>
        </div>
        <div class="metric-card">
            <div class="metric-icon">🏦</div>
            <div class="metric-label">Savings</div>
            <div class="metric-value" style="color:#00e5a0">{savings:,.0f}</div>
            <div class="metric-delta">{savings_pct:.1f}% of income</div>
        </div>
        <div class="metric-card">
            <div class="metric-icon">🛒</div>
            <div class="metric-label">Expenses</div>
            <div class="metric-value" style="color:#ff6b6b">{expenses:,.0f}</div>
            <div class="metric-delta">Monthly spend</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ──
    tab1, tab2 = st.tabs(["📈 Overview", "🎯 Goals & Plan"])

    with tab1:
        if income > 0:
            fig_overview = px.pie(
                names=["Savings", "Expenses"],
                values=[savings, expenses],
                title="Income Allocation",
                color_discrete_sequence=["#00e5a0", "#ff6b6b"],
                hole=0.5
            )
            fig_overview.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#ffffff", family="Space Grotesk", size=13),
                legend=dict(
                    font=dict(color="#ffffff", size=13),
                    bgcolor="rgba(15,32,68,0.6)",
                    bordercolor="rgba(0,212,255,0.3)",
                    borderwidth=1
                ),
                margin=dict(t=50, b=20, l=10, r=10),
                title_font=dict(color="#00d4ff", size=14)
            )
            fig_overview.update_traces(
                textfont=dict(color="#ffffff", size=13),
                insidetextfont=dict(color="#ffffff", size=13),
                outsidetextfont=dict(color="#ffffff", size=13)
            )
            st.plotly_chart(fig_overview, use_container_width=True, key="overview_donut")

            st.markdown("**📐 50/30/20 Budget Reference**")
            needs = income * 0.50
            wants = income * 0.30
            savings_rec = income * 0.20
            st.markdown(f"""
            <div style="display:grid; gap:8px; margin-top:8px;">
                <div class="metric-card">
                    <span style="color:#00d4ff">🏠 Needs (50%)</span> &nbsp;→&nbsp;
                    <strong>{needs:,.0f}</strong>
                </div>
                <div class="metric-card">
                    <span style="color:#ffd166">🎉 Wants (30%)</span> &nbsp;→&nbsp;
                    <strong>{wants:,.0f}</strong>
                </div>
                <div class="metric-card">
                    <span style="color:#00e5a0">💰 Savings (20%)</span> &nbsp;→&nbsp;
                    <strong>{savings_rec:,.0f}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align:center; padding:3rem; color:#4a6080;">
                <div style="font-size:2.5rem">💡</div>
                <div style="margin-top:0.5rem; font-size:0.85rem">
                    Enter your income &amp; savings in the sidebar to see your overview chart
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        if income > 0 and savings > 0:
            health = "🟢 Excellent" if savings_pct >= 20 else ("🟡 Good" if savings_pct >= 10 else "🔴 Low")
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:1rem">
                <div class="metric-icon">💪</div>
                <div class="metric-label">Savings Health</div>
                <div class="metric-value" style="font-size:1.1rem">{health}</div>
                <div class="metric-delta">You save {savings_pct:.1f}% of your income</div>
            </div>
            """, unsafe_allow_html=True)

            # ── Memory-aware goals display ────────────────────────────────────
            goals = st.session_state.memory.user_profile.get("goals", [])
            if goals:
                st.markdown("**🎯 Goals mentioned in chat**")
                for g in goals[-3:]:
                    st.markdown(f"""
                    <div class="metric-card" style="margin-bottom:6px; padding:0.6rem 1rem;">
                        <span style="font-size:0.8rem; color:#ffd166;">🎯 {g[:70]}</span>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("**📅 Savings Projection**")
            milestones = [
                ("3-month emergency fund", savings * 3),
                ("6-month emergency fund", savings * 6),
                ("Annual savings", savings * 12),
            ]
            for label, amount in milestones:
                months = amount / savings if savings > 0 else 0
                st.markdown(f"""
                <div class="metric-card" style="margin-bottom:6px; padding:0.6rem 1rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span style="font-size:0.8rem; color:#8fa8d0;">{label}</span>
                        <strong style="color:#00d4ff; font-family:'JetBrains Mono',monospace;">{amount:,.0f}</strong>
                    </div>
                    <div style="font-size:0.72rem; color:#4a6080; margin-top:2px;">
                        Reach in ~{months:.0f} months at current rate
                    </div>
                </div>
                """, unsafe_allow_html=True)

            if st.session_state.pie_charts:
                st.markdown("**🥧 Latest Trip/Plan Breakdown**")
                latest = st.session_state.pie_charts[-1]
                fig_latest = px.pie(
                    names=latest["labels"], values=latest["values"],
                    title=latest.get("title", "Budget Breakdown"),
                    color_discrete_sequence=["#00d4ff","#00e5a0","#ffd166","#ff6b6b","#a78bfa","#f97316"],
                    hole=0.35
                )
                fig_latest.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#ffffff", family="Space Grotesk", size=12),
                    legend=dict(
                        font=dict(color="#ffffff", size=12),
                        bgcolor="rgba(15,32,68,0.6)",
                        bordercolor="rgba(0,212,255,0.3)",
                        borderwidth=1
                    ),
                    margin=dict(t=50, b=20, l=10, r=10),
                    title_font=dict(color="#00d4ff", size=13)
                )
                fig_latest.update_traces(
                    textfont=dict(color="#ffffff", size=12),
                    insidetextfont=dict(color="#ffffff", size=12),
                    outsidetextfont=dict(color="#ffffff", size=12)
                )
                st.plotly_chart(fig_latest, use_container_width=True, key="latest_pie")
        else:
            st.info("🎯 Enter your income and savings in the sidebar to see your personalised goals plan.")