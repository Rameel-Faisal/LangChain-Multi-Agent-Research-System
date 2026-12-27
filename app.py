import time
from typing import Optional

import streamlit as st

from src.agents.agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)


# -----------------------------------------------------------------------------
# Page configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Researcher Agent | Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# -----------------------------------------------------------------------------
# Session state
# -----------------------------------------------------------------------------
DEFAULTS = {
    "results": {},
    "running": False,
    "done": False,
    "completed_steps": [],
    "current_step": None,
    "error": None,
    "topic_input": "",
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# -----------------------------------------------------------------------------
# Visual theme
# The input selectors below explicitly set the text colour, caret colour,
# input background, and placeholder colour. This prevents typed text from
# inheriting a low-contrast colour from the browser/Streamlit theme.
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Syne:wght@600;700;800&display=swap');

    :root {
        color-scheme: dark;
        --app-bg: #071321;
        --panel: #0e1e31;
        --panel-strong: #132740;
        --input-bg: #0b1a2c;
        --border: #29415d;
        --text: #f4f7fb;
        --muted: #b7c5d8;
        --subtle: #8fa3bd;
        --cyan: #38bdf8;
        --green: #4ade80;
        --purple: #a78bfa;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"] {
        background: var(--app-bg);
        color: var(--text);
        background-image:
            radial-gradient(circle at 8% 0%, rgba(14, 165, 233, 0.13), transparent 30%),
            radial-gradient(circle at 95% 15%, rgba(139, 92, 246, 0.12), transparent 28%),
            linear-gradient(180deg, #071321 0%, #0a1727 100%);
    }

    [data-testid="stHeader"] {
        background: rgba(7, 19, 33, 0.85);
    }

    #MainMenu, footer {visibility: hidden;}
    .block-container {
        max-width: 1280px;
        padding: 2rem 2.2rem 4rem;
    }

    /* Main headings and body text */
    h1, h2, h3, h4, p, label, li {
        color: var(--text);
    }
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"] p {
        color: var(--muted);
    }

    .hero {
        text-align: center;
        padding: 2.8rem 0 2.1rem;
    }
    .hero-eyebrow {
        color: var(--cyan);
        font: 500 0.72rem 'DM Mono', monospace;
        letter-spacing: 0.22em;
        text-transform: uppercase;
        margin-bottom: 0.9rem;
    }
    .hero h1 {
        color: var(--text);
        font: 800 clamp(2.5rem, 6vw, 4.5rem)/1.05 'Syne', sans-serif;
        letter-spacing: -0.035em;
        margin: 0 0 0.9rem;
    }
    .hero h1 span {
        color: var(--cyan);
    }
    .hero-sub {
        max-width: 690px;
        margin: 0 auto;
        color: #c1cede;
        font-size: 1.02rem;
        line-height: 1.7;
    }
    .section-heading {
        color: var(--text);
        font: 700 1.25rem 'Syne', sans-serif;
        margin: 0 0 1rem;
    }
    .section-kicker {
        color: var(--cyan);
        font: 500 0.7rem 'DM Mono', monospace;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        margin: 0 0 0.65rem;
    }
    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(56,189,248,.42), transparent);
        margin: 1.3rem 0 2rem;
    }

    /* Form surface */
    div[data-testid="stForm"] {
        background: rgba(14, 30, 49, 0.96);
        border: 1px solid #2b4664;
        border-radius: 18px;
        padding: 1.35rem 1.35rem 1.1rem;
        box-shadow: 0 14px 36px rgba(0,0,0,.24);
    }

    /* Strong-contrast topic input. Target Streamlit and BaseWeb wrappers. */
    div[data-testid="stTextInput"] label,
    div[data-testid="stTextInput"] label p {
        color: #dce8f7 !important;
        font: 600 0.88rem 'DM Sans', sans-serif !important;
    }
    div[data-testid="stTextInput"] div[data-baseweb="input"] {
        background: var(--input-bg) !important;
        border: 1px solid #45617f !important;
        border-radius: 12px !important;
        box-shadow: none !important;
        min-height: 3.2rem;
    }
    div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
        border: 1px solid var(--cyan) !important;
        box-shadow: 0 0 0 3px rgba(56,189,248,.18) !important;
    }
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextInput"] input:focus,
    .stTextInput input {
        background: transparent !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #ffffff !important;
        font: 500 1rem 'DM Sans', sans-serif !important;
        opacity: 1 !important;
    }
    div[data-testid="stTextInput"] input::placeholder,
    .stTextInput input::placeholder {
        color: #a9bad0 !important;
        -webkit-text-fill-color: #a9bad0 !important;
        opacity: 1 !important;
    }
    /* Keep browser autofill from turning the text pale or the field white. */
    div[data-testid="stTextInput"] input:-webkit-autofill,
    div[data-testid="stTextInput"] input:-webkit-autofill:hover,
    div[data-testid="stTextInput"] input:-webkit-autofill:focus {
        -webkit-text-fill-color: #ffffff !important;
        box-shadow: 0 0 0 1000px var(--input-bg) inset !important;
        caret-color: #ffffff !important;
    }

    /* Buttons */
    .stButton > button,
    div[data-testid="stFormSubmitButton"] button {
        width: 100%;
        min-height: 3rem;
        border: 0 !important;
        border-radius: 12px !important;
        background: linear-gradient(120deg, #0284c7, #6653c7) !important;
        color: #ffffff !important;
        font: 700 0.95rem 'Syne', sans-serif !important;
        box-shadow: 0 8px 22px rgba(2,132,199,.22);
        transition: transform .16s ease, box-shadow .16s ease;
    }
    .stButton > button:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        color: #ffffff !important;
        transform: translateY(-1px);
        box-shadow: 0 11px 26px rgba(2,132,199,.32);
        border: 0 !important;
    }
    .stDownloadButton > button {
        background: #17314b !important;
        color: #eaf4ff !important;
        border: 1px solid #42617f !important;
        border-radius: 10px !important;
    }

    /* Pipeline cards */
    .pipeline-card {
        background: rgba(14, 30, 49, .96);
        border: 1px solid #253d58;
        border-radius: 13px;
        padding: 1rem 1.1rem;
        margin-bottom: .75rem;
        display: flex;
        align-items: center;
        gap: .85rem;
    }
    .pipeline-card.active {
        border-color: #38bdf8;
        background: rgba(14, 48, 72, .78);
    }
    .pipeline-card.done {
        border-color: #26784b;
        background: rgba(13, 53, 42, .62);
    }
    .pipeline-number {
        color: #77cffa;
        font: 500 .72rem 'DM Mono', monospace;
        min-width: 1.7rem;
    }
    .pipeline-name {
        color: #f3f7fc;
        font-weight: 700;
        font-size: .96rem;
    }
    .pipeline-desc {
        color: #b6c5d8;
        font-size: .79rem;
        margin-top: .16rem;
    }
    .pipeline-status {
        margin-left: auto;
        white-space: nowrap;
        font: 500 .67rem 'DM Mono', monospace;
        letter-spacing: .04em;
        color: #a9bad0;
    }
    .pipeline-card.active .pipeline-status { color: #7dd3fc; }
    .pipeline-card.done .pipeline-status { color: #86efac; }

    /* Result surfaces and expanders */
    div[data-testid="stExpander"] {
        background: rgba(14, 30, 49, .78);
        border: 1px solid #2b435e;
        border-radius: 13px;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {
        color: #e3edf8 !important;
    }
    .result-intro {
        color: var(--muted);
        font-size: .9rem;
        margin: -.35rem 0 1rem;
    }
    .report-heading {
        color: #7dd3fc;
        font: 700 1.1rem 'Syne', sans-serif;
        margin: 1.4rem 0 .7rem;
    }
    .feedback-heading {
        color: #86efac;
        font: 700 1.1rem 'Syne', sans-serif;
        margin: 1.4rem 0 .7rem;
    }
    .notice {
        color: #8fa3bd;
        font: .7rem 'DM Mono', monospace;
        text-align: center;
        letter-spacing: .05em;
        margin-top: 3rem;
    }

    @media (max-width: 800px) {
        .block-container { padding: 1rem 1rem 3rem; }
        .hero { padding: 1.7rem 0 1.3rem; }
        div[data-testid="stForm"] { padding: 1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Pipeline progress helpers
# -----------------------------------------------------------------------------
STEPS = [
    ("search", "Search Agent", "Finds relevant web information"),
    ("reader", "Reader Agent", "Opens and extracts useful source content"),
    ("writer", "Writer Chain", "Turns the research into a structured report"),
    ("critic", "Critic Chain", "Reviews the report and gives feedback"),
]


def render_pipeline_html(completed_steps: list[str], current_step: Optional[str]) -> str:
    cards = []
    for index, (key, title, description) in enumerate(STEPS, start=1):
        if key in completed_steps:
            css_class = "done"
            status = "✓ COMPLETE"
        elif key == current_step:
            css_class = "active"
            status = "● RUNNING"
        else:
            css_class = ""
            status = "WAITING"

        cards.append(
            f"""
            <div class="pipeline-card {css_class}">
                <div class="pipeline-number">{index:02d}</div>
                <div>
                    <div class="pipeline-name">{title}</div>
                    <div class="pipeline-desc">{description}</div>
                </div>
                <div class="pipeline-status">{status}</div>
            </div>
            """
        )
    return "".join(cards)


# -----------------------------------------------------------------------------
# Hero
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-eyebrow">Multi-Agent AI Research</div>
        <h1>Researcher <span>Agent</span></h1>
        <p class="hero-sub">
            A team of specialized AI agents searches the web, reads useful sources,
            writes a research report, and evaluates the result.
        </p>
    </div>
    <div class="divider"></div>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Input and pipeline layout
# -----------------------------------------------------------------------------
col_input, col_pipeline = st.columns([1.08, 0.92], gap="large")

with col_input:
    st.markdown('<div class="section-kicker">Start a new research task</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">What would you like to research?</div>', unsafe_allow_html=True)

    with st.form("research_form", clear_on_submit=False):
        topic = st.text_input(
            "Research topic",
            placeholder="e.g. How are AI agents changing software engineering?",
            key="topic_input",
            help="Enter a focused topic. The agents will search for information and prepare a report.",
        )
        submitted = st.form_submit_button("⚡  Run research pipeline")

    st.markdown(
        "<p class='result-intro'>Examples: AI in healthcare · LLM agent architectures · Renewable energy storage</p>",
        unsafe_allow_html=True,
    )

with col_pipeline:
    st.markdown('<div class="section-kicker">Live workflow</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Research pipeline</div>', unsafe_allow_html=True)
    pipeline_placeholder = st.empty()
    pipeline_placeholder.markdown(
        render_pipeline_html(
            st.session_state.completed_steps,
            st.session_state.current_step if st.session_state.running else None,
        ),
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# Form submission
# -----------------------------------------------------------------------------
if submitted:
    if not st.session_state.topic_input.strip():
        st.warning("Please enter a research topic before starting.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.session_state.completed_steps = []
        st.session_state.current_step = "search"
        st.session_state.error = None
        st.rerun()


# -----------------------------------------------------------------------------
# Execute the existing four-stage research workflow
# -----------------------------------------------------------------------------
if st.session_state.running and not st.session_state.done:
    results = {}
    topic_value = st.session_state.topic_input.strip()
    completed = []

    def update_progress(active_step: Optional[str]) -> None:
        st.session_state.current_step = active_step
        st.session_state.completed_steps = list(completed)
        pipeline_placeholder.markdown(
            render_pipeline_html(completed, active_step),
            unsafe_allow_html=True,
        )

    try:
        # Step 1: Search Agent
        update_progress("search")
        with st.spinner("🔍 Search Agent is searching the web..."):
            search_agent = build_search_agent()
            search_response = search_agent.invoke(
                {
                    "messages": [
                        (
                            "user",
                            f"Find recent, reliable and detailed information about: {topic_value}",
                        )
                    ]
                }
            )
            results["search"] = search_response["messages"][-1].content
            st.session_state.results = dict(results)
        completed.append("search")

        # Step 2: Reader Agent
        update_progress("reader")
        with st.spinner("📄 Reader Agent is extracting useful source content..."):
            reader_agent = build_reader_agent()
            reader_response = reader_agent.invoke(
                {
                    "messages": [
                        (
                            "user",
                            f"Based on the following search results about '{topic_value}', "
                            "pick the most relevant URL and scrape it for deeper content.\n\n"
                            f"Search Results:\n{results['search'][:800]}",
                        )
                    ]
                }
            )
            results["reader"] = reader_response["messages"][-1].content
            st.session_state.results = dict(results)
        completed.append("reader")

        # Step 3: Writer Chain
        update_progress("writer")
        with st.spinner("✍️ Writer Chain is preparing your report..."):
            combined_research = (
                f"SEARCH RESULTS:\n{results['search']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
            )
            results["writer"] = writer_chain.invoke(
                {"topic": topic_value, "research": combined_research}
            )
            st.session_state.results = dict(results)
        completed.append("writer")

        # Step 4: Critic Chain
        update_progress("critic")
        with st.spinner("🧐 Critic Chain is reviewing the report..."):
            results["critic"] = critic_chain.invoke({"report": results["writer"]})
            st.session_state.results = dict(results)
        completed.append("critic")

        st.session_state.results = dict(results)
        st.session_state.completed_steps = list(completed)
        st.session_state.current_step = None
        st.session_state.running = False
        st.session_state.done = True
        st.rerun()

    except Exception as exc:
        st.session_state.running = False
        st.session_state.current_step = None
        st.session_state.completed_steps = list(completed)
        st.session_state.error = f"{type(exc).__name__}: {exc}"
        st.error(
            "The research pipeline stopped before all stages completed. "
            "Check the error below and the terminal for the full traceback."
        )
        st.exception(exc)


# -----------------------------------------------------------------------------
# Results
# -----------------------------------------------------------------------------
if st.session_state.error and not st.session_state.running:
    st.warning(f"Pipeline error: {st.session_state.error}")

results = st.session_state.results
if results:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-kicker">Research output</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Your results</div>', unsafe_allow_html=True)

    if "search" in results:
        with st.expander("🔎  Search Agent output", expanded=False):
            st.text(results["search"])

    if "reader" in results:
        with st.expander("📚  Reader Agent extracted content", expanded=False):
            st.text(results["reader"])

    if "writer" in results:
        st.markdown('<div class="report-heading">📝 Final research report</div>', unsafe_allow_html=True)
        st.markdown(results["writer"])
        st.download_button(
            label="⬇  Download research report (.md)",
            data=results["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    if "critic" in results:
        st.markdown('<div class="feedback-heading">🧐 Critic feedback</div>', unsafe_allow_html=True)
        st.markdown(results["critic"])


# -----------------------------------------------------------------------------
# Footer
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="notice">
        RESEARCHER AGENT · LANGCHAIN · GROQ · TAVILY · STREAMLIT
    </div>
    """,
    unsafe_allow_html=True,
)
