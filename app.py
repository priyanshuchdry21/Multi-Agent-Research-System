import streamlit as st
import time
from report_pdf import make_report_pdf
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Follow the visitor’s device theme automatically; no visible theme control.
dark_palette = {
    "bg": "#0a0a0f", "surface": "#17171f", "text": "#f0ebe0",
    "muted": "#b4aea5", "border": "#51443a", "accent": "#ff9a4d",
    "success": "#50c878", "placeholder": "#aaa49e", "glow": "rgba(255,140,50,.20)",
}
light_palette = {
    "bg": "#faf8f5", "surface": "#ffffff", "text": "#23212a",
    "muted": "#625b55", "border": "#c8b9ad", "accent": "#a8440b",
    "success": "#187341", "placeholder": "#726b65", "glow": "rgba(168,68,11,.15)",
}

def palette_css(palette):
    return ";".join(f"--rm-{key}:{value}" for key, value in palette.items())

theme_css = (
    f".stApp {{{palette_css(dark_palette)}; color-scheme:dark;}}"
    f"@media (prefers-color-scheme: light) {{.stApp {{{palette_css(light_palette)}; color-scheme:light;}}}}"
)
st.markdown(f"<style>{theme_css}</style>", unsafe_allow_html=True)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

/* ── Reset & base ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--rm-text);
}

.stApp {
    background: #0a0a0f;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08) 0%, transparent 55%);
}

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

/* ── Hero header ── */
.hero {
    text-align: center;
    padding: 3.5rem 0 2.5rem;
    position: relative;
}
.hero-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #ff8c32;
    margin-bottom: 1rem;
    opacity: 0.9;
}
.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800;
    line-height: 1.0;
    letter-spacing: -0.03em;
    color: #f0ebe0;
    margin: 0 0 1rem;
}
.hero h1 span {
    color: #ff8c32;
}
.hero-sub {
    font-size: 1.05rem;
    font-weight: 300;
    color: #a09890;
    max-width: 520px;
    margin: 0 auto;
    line-height: 1.65;
}

/* ── Divider ── */
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
    margin: 2rem 0;
}

/* ── Input card ── */
.input-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,140,50,0.15);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    backdrop-filter: blur(8px);
}

/* ── Streamlit input overrides ── */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,140,50,0.25) !important;
    border-radius: 10px !important;
    color: #f0ebe0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: #ff8c32 !important;
    box-shadow: 0 0 0 3px rgba(255,140,50,0.12) !important;
}
.stTextInput > label {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    color: #ff8c32 !important;
    font-weight: 500 !important;
}

/* ── Button ── */
.stButton > button {
    background: linear-gradient(135deg, #ff8c32 0%, #ff5a1a 100%) !important;
    color: #0a0a0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.04em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 2.2rem !important;
    cursor: pointer !important;
    transition: transform 0.15s, box-shadow 0.15s, opacity 0.15s !important;
    box-shadow: 0 4px 20px rgba(255,140,50,0.3) !important;
    width: 100%;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(255,140,50,0.4) !important;
    opacity: 0.95 !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ── Pipeline step cards ── */
.step-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s;
}
.step-card.active {
    border-color: rgba(255,140,50,0.4);
    background: rgba(255,140,50,0.04);
}
.step-card.done {
    border-color: rgba(80,200,120,0.3);
    background: rgba(80,200,120,0.03);
}
.step-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    border-radius: 14px 0 0 14px;
    background: rgba(255,255,255,0.05);
    transition: background 0.3s;
}
.step-card.active::before { background: #ff8c32; }
.step-card.done::before   { background: #50c878; }

.step-header {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin-bottom: 0.3rem;
}
.step-num {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.15em;
    color: #ff8c32;
    opacity: 0.7;
}
.step-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #f0ebe0;
}
.step-status {
    margin-left: auto;
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.1em;
}
.status-waiting  { color: #555; }
.status-running  { color: #ff8c32; }
.status-done     { color: #50c878; }

/* ── Result panels ── */
.result-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 1.8rem 2rem;
    margin-top: 1rem;
    margin-bottom: 1.5rem;
}
.result-panel-title {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #ff8c32;
    margin-bottom: 1rem;
    padding-bottom: 0.7rem;
    border-bottom: 1px solid rgba(255,140,50,0.15);
}
.result-content {
    font-size: 0.92rem;
    line-height: 1.8;
    color: #cdc8bf;
    white-space: pre-wrap;
    font-family: 'DM Sans', sans-serif;
}

/* ── Report & feedback panels ── */
.report-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,140,50,0.2);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
}
.feedback-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(80,200,120,0.2);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1rem;
}
.panel-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
    padding-bottom: 0.7rem;
}
.panel-label.orange {
    color: #ff8c32;
    border-bottom: 1px solid rgba(255,140,50,0.15);
}
.panel-label.green {
    color: #50c878;
    border-bottom: 1px solid rgba(80,200,120,0.15);
}

/* ── Progress text ── */
.stSpinner > div { color: #ff8c32 !important; }

/* ── Expander ── */
details summary {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    color: #a09890 !important;
    letter-spacing: 0.1em !important;
    cursor: pointer;
}

/* ── Section heading ── */
.section-heading {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #f0ebe0;
    margin: 2rem 0 1rem;
}

/* ── Toast-style notice ── */
.notice {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #605850;
    text-align: center;
    margin-top: 3rem;
    letter-spacing: 0.08em;
}

/* Theme-aware UI: keep input, typed text, placeholders and content in sync. */
.stApp {
    background-color: var(--rm-bg);
    color: var(--rm-text);

}
.stApp [data-testid="stMainBlockContainer"],
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] :is(p, li, h1, h2, h3, h4, h5, h6, strong, blockquote),
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stRadio"] label p {
    color: var(--rm-text);
}
.stApp .hero h1, .stApp .step-title, .stApp .section-heading {
    color: var(--rm-text);
}
.stApp .hero-eyebrow, .stApp .hero h1 span, .stApp .step-num,
.stApp .status-running, .stApp .result-panel-title, .stApp .panel-label.orange {
    color: var(--rm-accent);
}
.stApp .hero-sub, .stApp .notice, .stApp .status-waiting,
.stApp .step-card > div:not(.step-header), .stApp details summary {
    color: var(--rm-muted) !important;
}
.stApp .status-done, .stApp .panel-label.green {
    color: var(--rm-success);
}
.stApp .step-card, .stApp .result-panel, .stApp .report-panel, .stApp .feedback-panel,
.stApp .input-card, .stApp [data-testid="stExpander"] details {
    background: var(--rm-surface);
    border-color: var(--rm-border);
}
.stApp .result-content {
    color: var(--rm-text);
}
.stApp [data-testid="stTextInput"] [data-baseweb="input"],
.stApp [data-testid="stTextInput"] [data-baseweb="base-input"] {
    background: var(--rm-surface) !important;
    border-color: var(--rm-border) !important;
    border-radius: 10px;
}
.stApp [data-testid="stTextInput"] input {
    background: var(--rm-surface) !important;
    color: var(--rm-text) !important;
    -webkit-text-fill-color: var(--rm-text) !important;
    caret-color: var(--rm-accent) !important;
    border: 1px solid var(--rm-border) !important;
}
.stApp [data-testid="stTextInput"] input::placeholder {
    color: var(--rm-placeholder) !important;
    -webkit-text-fill-color: var(--rm-placeholder) !important;
    opacity: 1;
}
.stApp [data-testid="stTextInput"] input:focus {
    border-color: var(--rm-accent) !important;
    box-shadow: 0 0 0 3px var(--rm-glow) !important;
}
.stApp [data-testid="stTextInput"] [data-testid="stWidgetLabel"] p {
    color: var(--rm-accent);
}
.stApp .stButton > button [data-testid="stMarkdownContainer"] p {
    color: #0a0a0f !important;
}
.stApp [data-testid="stRadio"] [role="radiogroup"] label {
    color: var(--rm-text);
}
.stApp [data-testid="stDownloadButton"] button {
    background: var(--rm-surface);
    color: var(--rm-text);
    border-color: var(--rm-border);
}

.stApp [data-testid="stTextInput"] [data-testid="InputInstructions"],
.stApp [data-testid="stTextInput"] small {
    color: var(--rm-muted) !important;
}
@media (max-width: 640px) {
    .stApp .block-container { padding: 1.15rem 1rem 2rem; }
    .stApp .hero { padding: 1.4rem 0 1rem; }
    .stApp .hero h1 { font-size: clamp(1.8rem, 9vw, 3rem); overflow-wrap: anywhere; }
    .stApp .hero-sub { font-size: .95rem; }
    .stApp .step-card { padding: 1rem; }
    .stApp .report-panel, .stApp .feedback-panel, .stApp .result-panel { padding: 1rem; }
    .stApp [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    .stApp [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex: 1 1 100% !important;
        width: 100% !important;
        min-width: 0 !important;
    }
    .stApp [data-testid="stTextInput"] input { font-size: 16px !important; }
}

/* Original suggested-topic chips: same colors, now clickable. */
.stApp .st-key-suggestion_chips div[data-testid="stVerticalBlock"] {
    display:flex!important;flex-direction:row!important;flex-wrap:wrap!important;gap:.5rem!important;
}
.stApp .st-key-suggestion_chips div[data-testid="stElementContainer"] {
    width:fit-content!important;max-width:100%!important;
}
.stApp .st-key-suggestion_chips button {
    background:var(--rm-surface)!important;color:var(--rm-text)!important;
    border:1px solid var(--rm-border)!important;border-radius:6px!important;
    padding:.35rem .7rem!important;box-shadow:none!important;
    font-family:'DM Sans',sans-serif!important;font-weight:500!important;
    font-size:.75rem!important;letter-spacing:0!important;width:auto!important;
    min-height:34px!important;cursor:pointer!important;
}
/* Override the original orange primary-button black text on suggestions only.
   Keep the labels readable even while Streamlit disables the buttons during a run. */
.stApp .st-key-suggestion_chips .stButton > button,
.stApp .st-key-suggestion_chips .stButton > button [data-testid="stMarkdownContainer"],
.stApp .st-key-suggestion_chips .stButton > button [data-testid="stMarkdownContainer"] p,
.stApp .st-key-suggestion_chips .stButton > button p,
.stApp .st-key-suggestion_chips .stButton > button span {
    color:var(--rm-text)!important;
    -webkit-text-fill-color:var(--rm-text)!important;
    opacity:1!important;
}
.stApp .st-key-suggestion_chips .stButton > button:disabled {
    background:var(--rm-surface)!important;
    opacity:1!important;
    border-color:var(--rm-border)!important;
    cursor:not-allowed!important;
}
.stApp .st-key-suggestion_chips .stButton > button:disabled [data-testid="stMarkdownContainer"] p,
.stApp .st-key-suggestion_chips .stButton > button:disabled span {
    color:var(--rm-text)!important;
    -webkit-text-fill-color:var(--rm-text)!important;
    opacity:1!important;
}
.stApp .st-key-suggestion_chips button p {font-size:.75rem!important}
.stApp .st-key-suggestion_chips button:hover {border-color:var(--rm-accent)!important;transform:none!important;box-shadow:none!important}
.stApp .st-key-suggestion_chips button:focus-visible {outline:2px solid var(--rm-accent)!important;outline-offset:2px!important}
</style>
""", unsafe_allow_html=True)


# ── Helper: render a step card ────────────────────────────────────────────────
def step_card(num: str, title: str, state: str, desc: str = ""):
    status_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done":    ("✓ DONE",   "status-done"),
    }
    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")
    st.markdown(f"""
    <div class="step-card {card_cls}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-title">{title}</span>
            <span class="step-status {cls}">{label}</span>
        </div>
        {"<div style='font-size:0.82rem;color:var(--rm-muted);margin-top:0.3rem;'>"+desc+"</div>" if desc else ""}
    </div>
    """, unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
for key in ("results", "running", "done"):
    if key not in st.session_state:
        st.session_state[key] = {} if key == "results" else False


# Click a suggestion to run the original pipeline immediately.
def start_suggested_research(topic):
    st.session_state.topic_input = topic
    st.session_state.active_topic = topic
    st.session_state.results = {}
    st.session_state.running = True
    st.session_state.done = False

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate — searching, scraping, writing,
        and critiquing — to deliver a polished research report on any topic.
    </p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout: input left, pipeline right ───────────────────────────────────────
col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])

with col_input:
    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Quantum computing breakthroughs in 2025",
        key="topic_input",
        label_visibility="visible",
        disabled=st.session_state.running,
    )
    run_btn = st.button("⚡  Run Research Pipeline", use_container_width=True, disabled=st.session_state.running)

    # Original example chips, now genuine one-tap search controls.
    st.markdown('<span style="font-family:DM Mono,monospace;font-size:0.68rem;color:var(--rm-muted);letter-spacing:0.1em;">TRY →</span>', unsafe_allow_html=True)
    examples = ["LLM agents 2025", "CRISPR gene editing", "Fusion energy progress"]
    with st.container(key="suggestion_chips"):
        for i, ex in enumerate(examples):
            st.button(ex, key=f"suggest_{i}", on_click=start_suggested_research,
                      args=(ex,), disabled=st.session_state.running, use_container_width=False)

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)

    r = st.session_state.results
    done = st.session_state.done

    def s(step):
        if not r and not st.session_state.running:
            return "waiting"
        steps = ["search", "reader", "writer", "critic"]
        idx = steps.index(step)
        completed = list(r.keys())
        # figure out which steps are done
        if step in r:
            return "done"
        # which step is running now (first not in r)
        if st.session_state.running:
            for i, k in enumerate(steps):
                if k not in r:
                    return "running" if k == step else "waiting"
        return "waiting"

    step_card("01", "Search Agent",  s("search"), "Gathers recent web information")
    step_card("02", "Reader Agent",  s("reader"), "Scrapes & extracts deep content")
    step_card("03", "Writer Chain",  s("writer"), "Drafts the full research report")
    step_card("04", "Critic Chain",  s("critic"), "Reviews & scores the report")


# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.active_topic = topic.strip()
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.rerun()

if st.session_state.running and not st.session_state.done:
    results = {}
    topic_val = st.session_state.get("active_topic", st.session_state.topic_input)

    # ── Step 1: Search ──
    with st.spinner("🔍  Search Agent is working…"):
        search_agent = build_search_agent()
        sr = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
        })
        results["search"] = sr["messages"][-1].content
        st.session_state.results = dict(results)
    st.rerun() if False else None   # keep inline for now

    # ── Step 2: Reader ──
    with st.spinner("📄  Reader Agent is scraping top resources…"):
        reader_agent = build_reader_agent()
        rr = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic_val}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{results['search'][:800]}"
            )]
        })
        results["reader"] = rr["messages"][-1].content
        st.session_state.results = dict(results)

    # ── Step 3: Writer ──
    with st.spinner("✍️  Writer is drafting the report…"):
        research_combined = (
            f"SEARCH RESULTS:\n{results['search']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
        )
        results["writer"] = writer_chain.invoke({
            "topic": topic_val,
            "research": research_combined
        })
        st.session_state.results = dict(results)

    # ── Step 4: Critic ──
    with st.spinner("🧐  Critic is reviewing the report…"):
        results["critic"] = critic_chain.invoke({
            "report": results["writer"]
        })
        st.session_state.results = dict(results)

    st.session_state.running = False
    st.session_state.done = True
    st.rerun()


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Results</div>', unsafe_allow_html=True)

    # Raw outputs in expanders
    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Search Agent Output</div>'
                        f'<div class="result-content">{r["search"]}</div></div>', unsafe_allow_html=True)

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):
            st.markdown(f'<div class="result-panel"><div class="result-panel-title">Reader Agent Output</div>'
                        f'<div class="result-content">{r["reader"]}</div></div>', unsafe_allow_html=True)

    # Final report
    if "writer" in r:
        st.markdown("""
        <div class="report-panel">
            <div class="panel-label orange">📝 Final Research Report</div>
        """, unsafe_allow_html=True)
        st.markdown(r["writer"])   # render markdown natively
        st.markdown("</div>", unsafe_allow_html=True)

        # Download
        st.download_button(
            label="⬇  Download Report (PDF)",
            data=make_report_pdf(st.session_state.get("active_topic", st.session_state.topic_input), r["writer"]),
            file_name=f"research_report_{int(time.time())}.pdf",
            mime="application/pdf",
            on_click="ignore",
        )

    # Critic feedback
    if "critic" in r:
        st.markdown("""
        <div class="feedback-panel">
            <div class="panel-label green">🧐 Critic Feedback</div>
        """, unsafe_allow_html=True)
        st.markdown(r["critic"])
        st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="notice">
    ResearchMind · Powered by LangChain multi-agent pipeline · Built with Streamlit
</div>
""", unsafe_allow_html=True)
