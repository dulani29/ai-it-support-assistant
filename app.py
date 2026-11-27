import html
import json
import random
import re
import string
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import llm

BASE_DIR = Path(__file__).parent
KB_PATH = BASE_DIR / "data" / "knowledge_base.json"

st.set_page_config(
    page_title="TechSupport AI",
    page_icon="🛠️",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIORITY_LABELS = {
    "Low": "🟢 Low Priority",
    "Medium": "🟡 Medium Priority",
    "High": "🟠 High Priority",
    "Urgent": "🔴 Urgent Priority",
}

# ---------- Styling ----------
st.markdown("""
<style>
    :root {
        --blue: #0866ed; --blue-soft: #e8efff; --line: #e4e7ed;
        --text: #202534; --muted: #737987; --chat-bg: #f5f7fb;
        --sb-w: 280px;      /* left sidebar width  */
        --info-w: 280px;    /* right panel width   */
        --head-h: 72px;     /* chat header height  */
        --input-h: 108px;   /* input bar height    */
        --brand-h: 72px;    /* sidebar brand bar (lines up with the chat header) */
        --quick-h: 244px;   /* quick-actions block */
    }
    .stApp, .stApp button, .stApp textarea, .stApp input, .stApp [data-baseweb="select"] {
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    .stApp { background: #ffffff; }

    /* ---------- Sidebar ---------- */
    .st-key-side_brand, .st-key-side_top, .st-key-side_bottom { border-right: 1px solid var(--line); }
    .brand { color: var(--blue); font-size: 1.5rem; font-weight: 800; letter-spacing: -0.5px; margin: 0; }
    .st-key-side_brand, .st-key-drawer_brand { padding: 0 1.2rem; box-sizing: border-box; border-bottom: 1px solid var(--line); background: #fff; justify-content: center; }
    .st-key-side_top, .st-key-drawer_top { padding: 1.1rem 1.2rem 1rem 1.2rem; box-sizing: border-box; background: #fff; }
    .st-key-side_bottom, .st-key-drawer_bottom { padding: .9rem 1.2rem .9rem 1.2rem; box-sizing: border-box; border-top: 1px solid var(--line); background: #fff; gap: .5rem; }
    .section-label {
        font-weight: 700; color: #6b7180; font-size: .8rem; letter-spacing: .03em;
        text-transform: uppercase; margin: 0; padding-bottom: 1rem; /* Streamlit pulls the next block up, so pad */
    }
    /* buttons: left-aligned text like the target (Streamlit centres it by default) */
    .st-key-side_nav .stButton button, .st-key-drawer .stButton button, .st-key-info_pane .stButton button {
        justify-content: flex-start !important; text-align: left !important;
        border-radius: 9px; background: #ffffff; border: 1px solid #dfe3ea; color: var(--text);
        font-weight: 500; min-height: 2.2rem; padding: .25rem .8rem;
    }
    .st-key-side_nav .stButton button [data-testid="stMarkdownContainer"], .st-key-drawer .stButton button [data-testid="stMarkdownContainer"],
    .st-key-info_pane .stButton button [data-testid="stMarkdownContainer"],
    .st-key-side_nav .stButton button p, .st-key-drawer .stButton button p, .st-key-info_pane .stButton button p {
        width: 100%; text-align: left !important; margin: 0;
    }
    .st-key-side_nav .stButton button[kind="primary"], .st-key-drawer .stButton button[kind="primary"] {
        background: var(--blue); border-color: var(--blue); color: #fff;
        justify-content: center !important; font-weight: 700; min-height: 2.9rem; border-radius: 10px;
    }
    .st-key-side_nav .stButton button[kind="primary"] p, .st-key-drawer .stButton button[kind="primary"] p { text-align: center !important; color: #fff; }

    /* ticket cards: title on the first line, id + time smaller underneath */
    .st-key-side_nav [class*="st-key-tkt_"] button,
    .st-key-drawer [class*="st-key-tkt_"] button {
        border: 1px solid transparent !important; background: #ffffff; min-height: 3.4rem; padding: .5rem .8rem;
    }
    .st-key-side_nav [class*="st-key-tkt_"] button p,
    .st-key-drawer [class*="st-key-tkt_"] button p {
        white-space: pre-line; line-height: 1.35; font-size: .78rem; color: #737987;
    }
    .st-key-side_nav [class*="st-key-tkt_"] button p::first-line,
    .st-key-drawer [class*="st-key-tkt_"] button p::first-line {
        font-size: .93rem; font-weight: 600; color: var(--text);
    }
    .st-key-side_nav [class*="st-key-tkt_"] button:hover,
    .st-key-drawer [class*="st-key-tkt_"] button:hover { background: #f3f5fa; }
    .st-key-side_nav [class*="st-key-tkt_on_"] button,
    .st-key-drawer [class*="st-key-tkt_on_"] button {
        background: var(--blue-soft) !important; border-left: 3px solid var(--blue) !important;
    }

    /* ---------- Chat header bar ---------- */
    .st-key-header_bar {
        background: #ffffff; border-bottom: 1px solid var(--line);
        padding: 0 1.5rem; box-sizing: border-box; justify-content: center;
    }
    .online { color: #0ab86b; font-weight: 600; font-size: .85rem; line-height: 1.1; }
    .online .dot {
        display: inline-block; width: 9px; height: 9px; border-radius: 50%;
        background: #0ab86b; margin-right: 8px;
    }
    .ticket-title {
        font-size: 1.35rem; font-weight: 750; color: var(--text); line-height: 1.25;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .ticket-id {
        text-align: right; color: #6b7180; font-size: .85rem;
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }

    /* ---------- Conversation ---------- */
    .st-key-chat_area { background: var(--chat-bg); padding: 1.3rem 1.7rem; box-sizing: border-box; gap: 0; }
    .msg { display: flex; align-items: flex-start; gap: .9rem; margin: 0 0 1.1rem 0; width: 100%; }
    .msg-u { justify-content: flex-end; }
    .avatar {
        width: 40px; height: 40px; flex: 0 0 40px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        background: #e9ecf3; font-size: 1.35rem; line-height: 1;
    }
    .avatar.u { background: var(--blue); }
    .bubble {
        min-width: 0; max-width: 80%; box-sizing: border-box;
        padding: 1rem 1.3rem; border-radius: 13px; line-height: 1.55; font-size: .95rem;
        overflow-wrap: anywhere; color: var(--text);
    }
    .msg-a .bubble { background: #ffffff; border: 1px solid var(--line); box-shadow: 0 2px 7px #1725540d; flex: 0 1 auto; }
    .msg-u .bubble { background: var(--blue); color: #ffffff; flex: 0 1 auto; }
    .msg-head { display: flex; justify-content: space-between; gap: 2rem; font-weight: 700; margin-bottom: .35rem; }
    .msg-time { font-weight: 400; font-size: .78rem; opacity: .7; white-space: nowrap; }
    .bubble code { background: #eef0f5; border-radius: 5px; padding: 1px 6px; font-size: .88em; color: var(--text); }
    .msg-u .bubble code { background: #ffffff33; color: #fff; }

    /* ---------- Input bar ---------- */
    .st-key-input_bar {
        background: #ffffff; border-top: 1px solid var(--line);
        padding: .85rem 1.5rem 0 1.5rem; box-sizing: border-box; gap: .35rem;
    }
    [data-testid="stChatInput"], [data-testid="stChatInput"] div { background: #ffffff !important; }
    [data-testid="stChatInput"] { border: 1px solid #dfe3ea; border-radius: 26px; }
    [data-testid="stChatInput"] textarea { background: #ffffff !important; }
    [data-testid="stChatInput"] button { background: var(--blue) !important; border-radius: 11px; }
    [data-testid="stChatInput"] button svg { fill: #ffffff; color: #ffffff; }
    .small-muted { color: #818794; font-size: .78rem; text-align: center; }
    .small-muted b { color: var(--blue); }

    /* ---------- Right panel ---------- */
    .st-key-info_pane { background: #ffffff; border-left: 1px solid var(--line); padding: 1.1rem 1.2rem 1.5rem 1.2rem; box-sizing: border-box; gap: .55rem; }
    .panel-h { font-weight: 700; font-size: .92rem; color: var(--text); margin: 1rem 0 .5rem 0; }
    .block-end { height: 1rem; }
    .panel-h.first { margin-top: 0; }
    .metric-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .metric { background: #f0f2f7; border-radius: 12px; padding: 10px 6px; text-align: center; }
    .metric-label { color: var(--muted); font-size: .78rem; }
    .metric-value { color: var(--blue); font-size: 1.15rem; font-weight: 800; }
    .security {
        background: #eaf8ef; color: #0baf59; padding: 10px 12px;
        border-radius: 8px; margin: 0 0 7px 0; font-size: .85rem; font-weight: 600;
    }
    .st-key-info_pane .stButton button, .st-key-drawer_info .stButton button { background: #f0f2f6 !important; border-color: transparent !important; }
    [class*="st-key-escalate"] button { justify-content: center !important; background: #f5f6fa !important; border: 1px solid var(--line) !important; font-weight: 700; min-height: 2.8rem; }
    [class*="st-key-escalate"] button p { text-align: center !important; }
    .st-key-drawer_info { padding: .4rem 1.2rem 2.5rem 1.2rem; box-sizing: border-box; border-top: 1px solid var(--line); gap: .55rem; background: #fff; }
    .st-key-drawer_info .stButton button { justify-content: flex-start !important; }
    [data-testid="stChatInput"] textarea { font-size: 16px; } /* 16px stops iOS zooming in on focus */

    /* =====================================================================
       Desktop app shell: every pane is pinned to the window edges, so the
       page never scrolls and nothing depends on flow, heights or flexbox.
       ===================================================================== */
    @media (min-width: 992px) {
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
            overflow: hidden !important;
        }
        [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapseButton"] { display: none !important; }
        [data-testid="stMainBlockContainer"], .stMainBlockContainer, .block-container {
            padding: 0 !important; max-width: 100% !important;
        }


        /* never let Streamlit squash the children of a pinned pane */
        .st-key-side_brand > *, .st-key-side_top > *, .st-key-side_bottom > *,
        .st-key-header_bar > *, .st-key-chat_area > *, .st-key-input_bar > *,
        .st-key-info_pane > * { flex-shrink: 0 !important; }

        /* LEFT: brand on top, tickets in the middle, quick actions at the bottom */
        .st-key-side_brand  { position: fixed; top: 0; left: 0; width: var(--sb-w); height: var(--brand-h); z-index: 60; }
        .st-key-side_top    { position: fixed; top: var(--brand-h); bottom: var(--quick-h); left: 0; width: var(--sb-w); overflow-y: auto; z-index: 55; }
        .st-key-side_bottom { position: fixed; bottom: 0; left: 0; width: var(--sb-w); height: var(--quick-h); z-index: 60; }

        /* CENTRE: header on top, input at the bottom, only the conversation scrolls */
        /* Streamlit gives these blocks width:100%, which ignores `right`, so set the width explicitly */
        .st-key-header_bar, .st-key-input_bar, .st-key-chat_area {
            left: var(--sb-w) !important; right: auto !important;
            width: calc(100vw - var(--sb-w) - var(--info-w)) !important;
            max-width: none !important; min-width: 0 !important;
        }
        .st-key-header_bar { position: fixed; top: 0; height: var(--head-h); z-index: 50; }
        .st-key-input_bar  { position: fixed; bottom: 0; height: var(--input-h); z-index: 50; }
        .st-key-chat_area  {
            position: fixed; top: var(--head-h); bottom: var(--input-h);
            overflow-y: auto; overflow-x: hidden; z-index: 10;
        }
        .st-key-chat_area [data-testid="stElementContainer"]:has(iframe) { height: 0; min-height: 0; overflow: hidden; margin: 0; }

        /* RIGHT: full height, always visible */
        .st-key-info_pane { position: fixed; top: 0; bottom: 0; right: 0; width: var(--info-w); overflow-y: auto; z-index: 60; }
        .st-key-menu_btn, .st-key-drawer, .st-key-drawer_backdrop { display: none !important; }
    }
    /* =====================================================================
       Phones & tablets (< 992px): same idea, full width.
       Header on top, input at the bottom, conversation scrolls in between.
       The sidebar becomes Streamlit's slide-out drawer, and the right-panel
       content (session info, knowledge base, escalate) moves into that drawer.
       ===================================================================== */
    @media (max-width: 991px) {
        :root { --m-head-h: 64px; --m-input-h: 78px; }
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
            overflow: hidden !important;
        }
        [data-testid="stMainBlockContainer"], .stMainBlockContainer, .block-container {
            padding: 0 !important; max-width: 100% !important;
        }
        /* we use our own menu, so hide Streamlit's top bar and sidebar completely */
        [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapseButton"] { display: none !important; }
        .st-key-info_pane, .st-key-side_nav { display: none !important; }

        .st-key-header_bar > *, .st-key-chat_area > *, .st-key-input_bar > * { flex-shrink: 0 !important; }

        .st-key-header_bar, .st-key-input_bar, .st-key-chat_area {
            position: fixed !important; left: 0 !important; right: auto !important;
            width: 100vw !important; max-width: none !important; min-width: 0 !important; box-sizing: border-box;
        }
        /* header: left padding leaves room for the menu button */
        .st-key-header_bar { top: 0; height: var(--m-head-h); padding: 0 .8rem 0 3.6rem; z-index: 50; }
        .st-key-header_bar [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: .5rem !important; align-items: center; }
        .st-key-header_bar [data-testid="stHorizontalBlock"] > div { min-width: 0 !important; }
        .st-key-header_bar [data-testid="stHorizontalBlock"] > div:nth-child(1) { flex: 1 1 0 !important; width: auto !important; }
        .st-key-header_bar [data-testid="stHorizontalBlock"] > div:nth-child(2) { display: none !important; }
        .st-key-header_bar [data-testid="stHorizontalBlock"] > div:nth-child(3) { flex: 0 0 150px !important; width: 150px !important; }
        .st-key-header_bar [data-baseweb="select"] { font-size: .8rem; }
        .online { font-size: .72rem; }
        .ticket-title { font-size: 1rem; }

        .st-key-chat_area {
            top: var(--m-head-h); bottom: calc(var(--m-input-h) + env(safe-area-inset-bottom, 0px));
            padding: .9rem .8rem; overflow-y: auto; overflow-x: hidden; z-index: 10;
            -webkit-overflow-scrolling: touch;
        }
        .st-key-chat_area [data-testid="stElementContainer"]:has(iframe) { height: 0; min-height: 0; overflow: hidden; margin: 0; }
        .msg { gap: .55rem; margin-bottom: .9rem; }
        .avatar { width: 32px; height: 32px; flex: 0 0 32px; font-size: 1.1rem; }
        .bubble { max-width: 88%; padding: .8rem 1rem; font-size: .92rem; }
        .msg-head { gap: 1rem; }

        .st-key-input_bar {
            bottom: 0; height: calc(var(--m-input-h) + env(safe-area-inset-bottom, 0px));
            padding: .6rem .8rem calc(.6rem + env(safe-area-inset-bottom, 0px)) .8rem; z-index: 50;
        }
        .small-muted { display: none; }

        /* ☰ menu button, pinned inside the header */
        .st-key-menu_btn { position: fixed !important; top: 12px; left: 10px; width: 44px !important; z-index: 60; }
        .st-key-menu_btn button {
            width: 44px; height: 40px; min-height: 40px; padding: 0; border-radius: 10px;
            background: #ffffff; border: 1px solid #dfe3ea; justify-content: center;
        }
        .st-key-menu_btn button p { font-size: 1.25rem; line-height: 1; margin: 0; }

        /* slide-in menu + dark backdrop */
        .st-key-drawer_backdrop {
            position: fixed !important; top: 0; left: 0; width: 100vw !important; height: 100vh !important;
            z-index: 999; background: rgba(15, 23, 42, .45);
        }
        .st-key-drawer_backdrop > div, .st-key-drawer_backdrop .stButton { width: 100% !important; height: 100% !important; }
        .st-key-drawer_backdrop button { width: 100%; height: 100%; opacity: 0; cursor: default; }
        .st-key-drawer {
            position: fixed !important; top: 0; left: 0; bottom: 0; width: min(86vw, 340px) !important;
            background: #ffffff; z-index: 1000; overflow-y: auto; overflow-x: hidden; gap: 0 !important;
            box-shadow: 6px 0 28px rgba(15, 23, 42, .28); box-sizing: border-box;
            padding-bottom: env(safe-area-inset-bottom, 0px);
        }
        .st-key-drawer > * { flex-shrink: 0 !important; }
        .st-key-drawer_brand { height: 64px; justify-content: center; border-bottom: 1px solid var(--line); box-sizing: border-box; background: #fff; }
        .st-key-drawer_top { box-sizing: border-box; background: #fff; }
        .st-key-drawer_bottom { box-sizing: border-box; border-top: 1px solid var(--line); background: #fff; gap: .5rem; }
        .st-key-drawer_close { position: absolute !important; top: 12px; right: 10px; width: 44px !important; z-index: 5; }
        .st-key-drawer_close button { width: 44px; height: 40px; min-height: 40px; padding: 0; justify-content: center !important; border-radius: 10px; }
        .st-key-drawer_close button p { text-align: center !important; font-size: 1.1rem; }
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_articles():
    with KB_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def make_ticket_id():
    return "TKT-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=7))


STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "have", "has", "from", "are", "was", "but",
    "not", "can", "cannot", "cant", "how", "why", "what", "when", "you", "your", "its", "keeps",
    "need", "help", "get", "got", "does", "did", "into", "out", "all", "any", "trouble",
}


def _stem(word):
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def match_articles(question, articles):
    cleaned = [t.strip(".,!?;:()[]{}\"'").lower() for t in question.split()]
    terms = {_stem(t) for t in cleaned if len(t) > 2 and t not in STOPWORDS}
    scored = []
    for article in articles:
        title_text = (article["title"] + " " + article["category"]).lower()
        body_text = " ".join(
            [article["problem"]] + article.get("keywords", []) + article.get("steps", [])
        ).lower()
        score = sum(2 for t in terms if t in title_text) + sum(1 for t in terms if t in body_text)
        if score:
            scored.append((score, article))
    return [article for _, article in sorted(scored, key=lambda x: x[0], reverse=True)]


def assistant_reply(question, articles):
    matches = match_articles(question, articles)
    if not matches:
        return (
            "I couldn't find a close match in the current support knowledge base. "
            "Please check the wording, add the affected device or application, and try again. "
            "If the issue is urgent or affects multiple users, escalate it to your IT team.",
            []
        )
    article = matches[0]
    lines = [
        f"Hi! I found a troubleshooting guide for **{article['title']}**.",
        "",
        "**Let's try these steps:**",
    ]
    for i, step in enumerate(article["steps"], 1):
        lines.append(f"{i}. {step}")
    lines.extend(["", article.get("when_to_escalate", "Contact IT support if the issue continues.")])
    return "\n".join(lines), matches


MAX_LLM_CALLS_PER_SESSION = 30


def smart_reply(question, history):
    """Return (reply, matches, redacted). Uses Gemini when configured, else the keyword guide."""
    if llm.looks_sensitive(question):
        return (
            "For your security I did not process that message because it looks like it contains a "
            "password or API key. Please never share secrets in this chat. If you shared a real "
            "one, change it now. Describe the problem without the secret and I'll help.",
            [], True,
        )

    matches = match_articles(question, articles)
    stats = st.session_state.llm_stats
    stats["error"] = None
    if not llm.is_configured():
        stats["mode"] = "kb"
    elif stats["calls"] >= MAX_LLM_CALLS_PER_SESSION:
        stats["mode"] = "kb"
        stats["error"] = "Session AI limit reached, using knowledge-base answers."
    else:
        try:
            result = llm.generate_answer(question, history, matches, articles)
            stats["mode"] = "ai"
            stats["calls"] += 1
            stats["tokens"] += result["tokens"]
            stats["last_ms"] = result["ms"]
            return result["text"], matches[:3], False
        except Exception as exc:  # quota, network, bad key, safety block ...
            stats["mode"] = "kb"
            error_code = getattr(exc, "code", None)
            error_message = str(exc)
            api_key = llm.get_api_key()
            if api_key:
                error_message = error_message.replace(api_key, "[redacted]")
            stats["error"] = f"{type(exc).__name__}"
            if error_code is not None:
                stats["error"] += f" (code {error_code})"
            if error_message:
                stats["error"] += f": {error_message[:160]}"

    reply, kb_matches = assistant_reply(question, articles)
    return reply, kb_matches, False


def message_html(msg):
    """Render one chat message as an avatar + bubble row (text is HTML-escaped first)."""
    text = html.escape(msg["content"])
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    body = "<br>".join(text.split("\n"))
    if msg["role"] == "user":
        return (
            '<div class="msg msg-u"><div class="bubble">'
            f'<div class="msg-head"><span>You</span><span class="msg-time">{msg["time"]}</span></div>'
            f'<div>{body}</div></div><div class="avatar u">👤</div></div>'
        )
    return (
        '<div class="msg msg-a"><div class="avatar">🤖</div><div class="bubble">'
        f'<div class="msg-head"><span>TechSupport AI</span><span class="msg-time">{msg["time"]}</span></div>'
        f'<div>{body}</div></div></div>'
    )


def add_message(role, content):
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "time": time.strftime("%I:%M %p"),
    })


# ---------- Session state ----------
def new_ticket_dict(greeting):
    return {
        "id": make_ticket_id(),
        "title": "New IT support conversation",
        "priority": "Medium",
        "created": time.strftime("%I:%M %p"),
        "messages": [{"role": "assistant", "content": greeting, "time": time.strftime("%I:%M %p")}],
    }


if "tickets" not in st.session_state:
    st.session_state.tickets = [new_ticket_dict(
        "Hello! I'm TechSupport AI. Describe your IT issue and I'll look for a relevant troubleshooting guide in the knowledge base."
    )]
if "active_ticket" not in st.session_state:
    st.session_state.active_ticket = 0
if "messages" not in st.session_state:
    st.session_state.messages = st.session_state.tickets[0]["messages"]
if "message_count" not in st.session_state:
    st.session_state.message_count = 0
if "llm_stats" not in st.session_state:
    st.session_state.llm_stats = {"calls": 0, "tokens": 0, "last_ms": 0, "mode": "ai" if llm.is_configured() else "kb", "error": None}
if "last_matches" not in st.session_state:
    st.session_state.last_matches = []

articles = load_articles()
ticket = st.session_state.tickets[st.session_state.active_ticket]

def close_drawer():
    """Close the mobile slide-in menu."""
    st.session_state.drawer_open = False


def render_info_panel(prefix):
    """Session info, security status, knowledge base and escalate button.
    Rendered twice: in the right column (desktop) and in the slide-in menu (mobile);
    CSS shows only the copy that fits the screen. `prefix` keeps widget keys unique."""
    metrics = [
        ("Messages", len(st.session_state.messages)),
        ("Articles", len(articles)),
        ("Matches", len(st.session_state.last_matches)),
        ("Priority", ticket["priority"]),
    ]
    metric_html = "".join(
        f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>'
        for label, value in metrics
    )
    st.markdown(
        '<div class="panel-h first">📊 Session Info</div>'
        f'<div class="metric-grid">{metric_html}</div>'
        '<div class="panel-h">🔒 Security Status</div>'
        '<div class="security">✅ Secrets filter enabled</div>'
        '<div class="security">✅ Answers grounded in KB</div>'
        '<div class="security">✅ Human escalation guidance</div>'
        '<div class="panel-h">📚 Knowledge Base</div><div class="block-end"></div>',
        unsafe_allow_html=True,
    )
    for article in articles[:4]:
        if st.button(article["title"], key=f"kb_{prefix}_{article['id']}", use_container_width=True):
            st.session_state.pending_prompt = article["title"]
            close_drawer()
            st.rerun()

    st.divider()
    if st.button("👤 Escalate to Human Agent", key=f"escalate_{prefix}", use_container_width=True):
        add_message(
            "assistant",
            "Your issue has been marked for human support. In this demo, no real ticket is sent to a company service desk. Please contact your authorized IT support team and share the ticket ID shown above.",
        )
        ticket["messages"] = st.session_state.messages
        close_drawer()
        st.rerun()

    st.caption("Demo project · Do not enter passwords, API keys, or confidential company information.")


QUICK_ACTIONS = {
    "🔑 Reset Password": "I forgot my password and cannot log in.",
    "🌐 VPN Issues": "I cannot connect to the VPN.",
    "📧 Email Setup": "I am having trouble setting up my email.",
    "💿 Software Install": "I need help installing software.",
}


def render_nav(p):
    """Brand, tickets and quick actions. p = "side" (desktop sidebar) or "drawer" (mobile menu)."""
    with st.container(key=f"{p}_brand"):
        st.markdown('<div class="brand">🛠️ TechSupport AI</div>', unsafe_allow_html=True)

    with st.container(key=f"{p}_top"):
        if st.button("＋ New Support Ticket", key=f"new_{p}", use_container_width=True, type="primary"):
            new_ticket = new_ticket_dict("Hello! I'm TechSupport AI. What technical problem can I help you troubleshoot?")
            st.session_state.tickets.insert(0, new_ticket)
            st.session_state.active_ticket = 0
            st.session_state.messages = new_ticket["messages"]
            st.session_state.last_matches = []
            close_drawer()
            st.rerun()

        st.markdown('<div class="section-label">Recent Tickets</div>', unsafe_allow_html=True)
        for idx, item in enumerate(st.session_state.tickets):
            is_active = idx == st.session_state.active_ticket
            short = f"{item['title'][:28]}{'…' if len(item['title']) > 28 else ''}"
            label = f"{short}\n{item['id']} • {item.get('created', '')}"
            key = f"tkt_{'on_' if is_active else ''}{p}_{item['id']}"
            if st.button(label, key=key, use_container_width=True):
                st.session_state.active_ticket = idx
                st.session_state.messages = item["messages"]
                close_drawer()
                st.rerun()

    with st.container(key=f"{p}_bottom"):
        st.markdown('<div class="section-label">Quick Actions</div>', unsafe_allow_html=True)
        for label, prompt in QUICK_ACTIONS.items():
            if st.button(label, key=f"quick_{p}_{label}", use_container_width=True):
                st.session_state.pending_prompt = prompt
                close_drawer()
                st.rerun()


# ---------- Left nav (desktop): pinned panes in the main page, no dependency on st.sidebar ----------
with st.container(key="side_nav"):
    render_nav("side")

# Keep the current ticket object in sync with its messages.
ticket = st.session_state.tickets[st.session_state.active_ticket]
ticket["messages"] = st.session_state.messages

# ---------- Main layout ----------
main_col, info_col = st.columns([4.2, 1.45], gap="small")

with main_col, st.container(key="main_pane"):
    # Chat header (stays at the top)
    with st.container(key="header_bar"):
        # Mobile only (hidden by CSS on desktop): opens the slide-in menu
        if st.button("☰", key="menu_btn"):
            st.session_state.drawer_open = True
            st.rerun()
        h_title, h_id, h_prio = st.columns([3.4, 1.5, 1.6], vertical_alignment="center")
        with h_title:
            ai_on = llm.is_configured() and st.session_state.llm_stats["mode"] == "ai"
            online_label = "Gemini AI Assistant Online" if ai_on else "Knowledge Base Assistant Online"
            st.markdown(f'<div class="online"><span class="dot"></span>{online_label}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="ticket-title">{ticket["title"]}</div>', unsafe_allow_html=True)
        with h_id:
            st.markdown(f'<div class="ticket-id">Ticket {ticket["id"]}</div>', unsafe_allow_html=True)
        with h_prio:
            options = list(PRIORITY_LABELS)
            ticket["priority"] = st.selectbox(
                "Priority",
                options,
                index=options.index(ticket["priority"]),
                format_func=lambda p: PRIORITY_LABELS[p],
                label_visibility="collapsed",
                key=f"priority_{ticket['id']}",
            )

    # Conversation (the only part of the centre pane that scrolls)
    chat_box = st.container(key="chat_area")
    with chat_box:
        # One HTML block (no blank lines) so Streamlit renders it exactly as written.
        st.markdown(
            "".join(message_html(m) for m in st.session_state.messages),
            unsafe_allow_html=True,
        )

        # Keep the newest message in view. The HTML comment changes with every new
        # message / ticket, so Streamlit re-runs the script.
        components.html(
            f"""<!-- {len(st.session_state.messages)}-{ticket['id']} -->
<script>
  const scrollChat = () => {{
    const el = window.parent.document.querySelector('.st-key-chat_area');
    if (el) el.scrollTop = el.scrollHeight;
  }};
  scrollChat();
  setTimeout(scrollChat, 150);
</script>""",
            height=0,
        )

    # Input (stays at the bottom)
    with st.container(key="input_bar"):
        pending = st.session_state.pop("pending_prompt", None)
        user_input = st.chat_input("Describe your IT issue...")
        st.markdown(
            '<div class="small-muted">Powered by <b>Python</b> + <b>Streamlit</b> + <b>Gemini AI</b> + <b>Curated IT Knowledge Base</b></div>',
            unsafe_allow_html=True,
        )

    question_to_process = pending or user_input
    if question_to_process:
        history = list(st.session_state.messages)  # chat so far, without the new question
        add_message("user", question_to_process)
        with chat_box:  # show the question and a spinner right away
            st.markdown(message_html(st.session_state.messages[-1]), unsafe_allow_html=True)
            with st.spinner("TechSupport AI is thinking..."):
                reply, matches, redacted = smart_reply(question_to_process, history)
        if redacted:  # never keep a possible secret in the chat history
            st.session_state.messages[-1]["content"] = "[Message hidden: it looked like it contained a password or key.]"
        add_message("assistant", reply)
        st.session_state.last_matches = matches
        st.session_state.message_count += 2
        words = ("Sensitive message removed" if redacted else question_to_process).strip().split()
        if ticket["title"] == "New IT support conversation":
            ticket["title"] = " ".join(words[:8]) + ("..." if len(words) > 8 else "")
        ticket["messages"] = st.session_state.messages
        st.rerun()

# ---------- Right panel (desktop) ----------
with info_col, st.container(key="info_pane"):
    render_info_panel("r")

# ---------- Slide-in menu (mobile only; CSS hides it on desktop) ----------
if st.session_state.get("drawer_open"):
    if st.button(" ", key="drawer_backdrop"):  # tapping the dark area closes the menu
        close_drawer()
        st.rerun()
    with st.container(key="drawer"):
        if st.button("✕", key="drawer_close"):
            close_drawer()
            st.rerun()
        render_nav("drawer")
        with st.container(key="drawer_info"):
            render_info_panel("m")
