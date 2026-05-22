"""Streamlit entry point for the AI automated code reviewer."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import streamlit as st
import streamlit.components.v1 as components

from reviewer import review_code
from utils.prompts import SUPPORTED_LANGUAGE_OPTIONS, code_fence_language
from utils.validation import is_valid_code

st.set_page_config(
    page_title="AI Automated Code Reviewer",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def inject_styles() -> None:
    """Apply modern developer terminal-inspired theme with neon accents."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600;700&display=swap');
            
            :root {
                --bg-dark: #0a0e27;
                --bg-darker: #050810;
                --bg-surface: rgba(15, 18, 35, 0.6);
                --bg-surface-light: rgba(25, 30, 55, 0.5);
                --accent-neon: #00ff88;
                --accent-neon-glow: rgba(0, 255, 136, 0.2);
                --accent-neon-dark: #00d966;
                --accent-teal: #00bfa5;
                --accent-blue: #00a8ff;
                --text-primary: #e8eef5;
                --text-secondary: #a0adc0;
                --text-muted: #7a86a0;
                --border-subtle: rgba(0, 255, 136, 0.1);
                --border-subtle-light: rgba(100, 150, 200, 0.08);
            }

            * {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            }

            html, body, [data-testid="stAppViewContainer"] {
                background: linear-gradient(135deg, var(--bg-darker) 0%, var(--bg-dark) 50%, rgba(0, 20, 40, 0.8) 100%);
            }

            .stApp {
                background: transparent;
                color: var(--text-primary);
            }

            /* Remove sidebar entirely */
            [data-testid="stSidebar"] {
                display: none !important;
            }

            /* Top Navigation Bar */
            .header-container {
                background: linear-gradient(90deg, rgba(5, 8, 16, 0.95) 0%, rgba(10, 14, 39, 0.85) 100%);
                border-bottom: 1px solid var(--border-subtle);
                padding: 1rem 2rem;
                margin: -1rem -1rem 2rem -1rem;
                display: flex;
                align-items: center;
                justify-content: space-between;
                backdrop-filter: blur(10px);
                box-shadow: 0 4px 20px rgba(0, 255, 136, 0.05);
            }

            .header-left {
                display: flex;
                align-items: center;
                gap: 1rem;
            }

            .header-right {
                display: flex;
                align-items: center;
                gap: 0.75rem;
            }

            .top-button {
                background: rgba(0, 255, 136, 0.08);
                border: 1px solid rgba(0, 255, 136, 0.18);
                color: var(--text-primary);
                padding: 0.65rem 1rem;
                border-radius: 999px;
                font-size: 0.85rem;
                font-weight: 700;
                cursor: pointer;
                transition: all 0.25s ease;
            }

            .top-button:hover {
                background: rgba(0, 255, 136, 0.16);
                box-shadow: 0 0 18px rgba(0, 255, 136, 0.12);
            }

            .header-title {
                font-size: 1.5rem;
                font-weight: 700;
                background: linear-gradient(90deg, var(--accent-neon) 0%, var(--accent-teal) 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                margin: 0;
                font-family: 'JetBrains Mono', monospace;
                letter-spacing: 0.5px;
            }

            .header-subtitle {
                font-size: 0.85rem;
                color: var(--text-muted);
                margin-top: 0.25rem;
            }

            .terminal-icon {
                font-size: 1.75rem;
                filter: drop-shadow(0 0 8px rgba(0, 255, 136, 0.3));
            }

            /* Main Editor Section */
            .editor-container {
                background: var(--bg-surface);
                border: 1px solid var(--border-subtle);
                border-radius: 16px;
                padding: 0;
                margin-bottom: 2rem;
                backdrop-filter: blur(20px);
                box-shadow: 0 8px 32px rgba(0, 255, 136, 0.08),
                            inset 0 1px 0 rgba(0, 255, 136, 0.1);
                overflow: hidden;
            }

            .editor-header {
                background: linear-gradient(90deg, rgba(0, 255, 136, 0.05) 0%, rgba(0, 168, 255, 0.05) 100%);
                border-bottom: 1px solid var(--border-subtle);
                padding: 1rem 1.5rem;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }

            .editor-tabs {
                display: flex;
                gap: 2rem;
                font-size: 0.95rem;
                font-weight: 600;
            }

            .editor-tab {
                color: var(--text-secondary);
                cursor: pointer;
                padding: 0.5rem 0;
                border-bottom: 2px solid transparent;
                transition: all 0.3s ease;
            }

            .editor-tab.active {
                color: var(--accent-neon);
                border-bottom-color: var(--accent-neon);
                text-shadow: 0 0 8px rgba(0, 255, 136, 0.5);
            }

            .editor-tab:hover {
                color: var(--accent-neon);
            }

            .editor-controls {
                display: flex;
                gap: 0.5rem;
                align-items: center;
            }

            .language-selector {
                background: rgba(0, 255, 136, 0.08);
                border: 1px solid var(--border-subtle);
                color: var(--text-primary);
                padding: 0.5rem 1rem;
                border-radius: 8px;
                font-size: 0.9rem;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
            }

            .language-selector:hover {
                background: rgba(0, 255, 136, 0.15);
                border-color: var(--accent-neon);
                box-shadow: 0 0 12px rgba(0, 255, 136, 0.2);
            }

            .editor-content {
                padding: 1.5rem;
            }

            /* Code Input Area */
            .stTextArea textarea {
                background: var(--bg-darker) !important;
                color: var(--text-primary) !important;
                border: 1px solid var(--border-subtle-light) !important;
                border-radius: 12px !important;
                font-family: 'JetBrains Mono', monospace !important;
                font-size: 0.95rem !important;
                line-height: 1.7 !important;
                padding: 1.5rem !important;
                box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.3) !important;
                transition: all 0.3s ease !important;
            }

            .stTextArea textarea:focus {
                border-color: var(--accent-neon) !important;
                box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.3),
                            0 0 20px rgba(0, 255, 136, 0.15) !important;
            }

            .stTextArea textarea::placeholder {
                color: var(--text-muted) !important;
                opacity: 0.5 !important;
            }

            /* Labels */
            .stTextArea label,
            .stSelectbox label {
                font-weight: 700 !important;
                color: var(--text-primary) !important;
                font-size: 0.95rem !important;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 0.75rem !important;
            }

            /* Selectbox Styling */
            [data-testid="stSelectbox"] > div > div {
                background: var(--bg-darker) !important;
            }

            [data-testid="stSelectbox"] div[data-baseweb="select"] {
                background: rgba(15, 18, 35, 0.8) !important;
            }

            [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
                background: rgba(15, 18, 35, 0.8) !important;
                border: 1px solid var(--border-subtle-light) !important;
                border-radius: 10px !important;
                color: var(--text-primary) !important;
            }

            [data-testid="stSelectbox"] svg {
                fill: var(--accent-neon) !important;
            }

            /* Buttons */
            .stButton > button {
                background: linear-gradient(135deg, var(--accent-neon) 0%, var(--accent-teal) 100%) !important;
                color: var(--bg-dark) !important;
                border: none !important;
                border-radius: 12px !important;
                font-weight: 700 !important;
                font-size: 1rem !important;
                padding: 0.9rem 2rem !important;
                box-shadow: 0 8px 24px rgba(0, 255, 136, 0.3),
                            0 0 20px rgba(0, 255, 136, 0.2) !important;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
                letter-spacing: 0.5px;
                text-transform: uppercase;
            }

            .stButton > button:hover {
                transform: translateY(-2px) !important;
                box-shadow: 0 12px 32px rgba(0, 255, 136, 0.4),
                            0 0 30px rgba(0, 255, 136, 0.3) !important;
            }

            .stButton > button:active {
                transform: translateY(0) !important;
            }

            /* Secondary Button */
            .stButton > button[kind="secondary"] {
                background: rgba(0, 255, 136, 0.1) !important;
                color: var(--accent-neon) !important;
                border: 1.5px solid var(--accent-neon) !important;
                box-shadow: 0 0 16px rgba(0, 255, 136, 0.1) !important;
            }

            .stButton > button[kind="secondary"]:hover {
                background: rgba(0, 255, 136, 0.15) !important;
                box-shadow: 0 0 24px rgba(0, 255, 136, 0.3) !important;
            }

            /* Download Button */
            .stDownloadButton > button {
                background: rgba(0, 255, 136, 0.1) !important;
                color: var(--accent-neon) !important;
                border: 1.5px solid var(--accent-neon) !important;
                border-radius: 12px !important;
                font-weight: 700 !important;
                box-shadow: 0 0 16px rgba(0, 255, 136, 0.1) !important;
                transition: all 0.3s ease !important;
            }

            .stDownloadButton > button:hover {
                background: rgba(0, 255, 136, 0.15) !important;
                box-shadow: 0 0 24px rgba(0, 255, 136, 0.3) !important;
            }

            /* Alert Messages */
            .stInfo, .stSuccess, .stError, .stWarning {
                border-radius: 12px !important;
                border-left: 4px solid !important;
                backdrop-filter: blur(10px);
            }

            .stSuccess {
                background: rgba(0, 255, 136, 0.1) !important;
                border-left-color: var(--accent-neon) !important;
                color: var(--accent-neon) !important;
            }

            .stError {
                background: rgba(255, 80, 80, 0.1) !important;
                border-left-color: #ff5050 !important;
                color: #ff8080 !important;
            }

            .stWarning {
                background: rgba(255, 200, 0, 0.1) !important;
                border-left-color: #ffc800 !important;
                color: #ffd700 !important;
            }

            .stInfo {
                background: rgba(0, 168, 255, 0.1) !important;
                border-left-color: var(--accent-blue) !important;
                color: var(--accent-blue) !important;
            }

            /* Code Block */
            .stCodeBlock {
                border-radius: 12px !important;
                border: 1px solid var(--border-subtle) !important;
                background: rgba(5, 8, 16, 0.8) !important;
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2) !important;
            }

            /* Review Results Section */
            .review-container {
                background: var(--bg-surface);
                border: 1px solid var(--border-subtle);
                border-radius: 16px;
                padding: 2rem;
                margin: 2rem 0;
                backdrop-filter: blur(20px);
                box-shadow: 0 8px 32px rgba(0, 255, 136, 0.08);
            }

            .review-header {
                font-size: 1.5rem;
                font-weight: 700;
                color: var(--accent-neon);
                margin-bottom: 1.5rem;
                text-transform: uppercase;
                letter-spacing: 1px;
                text-shadow: 0 0 8px rgba(0, 255, 136, 0.3);
            }

            .review-content {
                color: var(--text-primary);
                line-height: 1.8;
                font-size: 0.95rem;
            }

            /* Expander Styling */
            [data-testid="stExpander"] {
                background: var(--bg-surface) !important;
                border: 1px solid var(--border-subtle) !important;
                border-radius: 12px !important;
                box-shadow: 0 4px 16px rgba(0, 255, 136, 0.05) !important;
            }

            [data-testid="stExpander"] > button {
                color: var(--text-primary) !important;
                font-weight: 600 !important;
            }

            [data-testid="stExpander"] > button:hover {
                color: var(--accent-neon) !important;
            }

            /* Loading Animation */
            @keyframes scan {
                0%, 100% { box-shadow: 0 0 0 rgba(0, 255, 136, 0.5), inset 0 0 20px rgba(0, 255, 136, 0.1); }
                50% { box-shadow: 0 0 24px rgba(0, 255, 136, 0.3), inset 0 0 20px rgba(0, 255, 136, 0.2); }
            }

            .reviewing {
                animation: scan 1.5s ease-in-out infinite;
            }

            /* Spinner Styling */
            .stSpinner > div {
                border-top-color: var(--accent-neon) !important;
            }

            /* Divider */
            .divider {
                height: 1px;
                background: linear-gradient(90deg, transparent, var(--border-subtle), transparent);
                margin: 2rem 0;
            }

            /* Responsive Design */
            @media (max-width: 768px) {
                .header-container {
                    flex-direction: column;
                    gap: 1rem;
                    padding: 1rem;
                }

                .editor-tabs {
                    font-size: 0.85rem;
                    gap: 1rem;
                }

                .stTextArea textarea {
                    font-size: 0.9rem !important;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_state() -> None:
    """Create default session state values once."""
    defaults = {
        "selected_language_label": "🐍 Python",
        "source_code": "",
        "latest_review": "",
        "review_history": [],
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def extract_review_insights(review_text: str) -> dict:
    """Derive lightweight UI insights from review text for summary cards."""
    lower_text = review_text.lower()
    issue_count = max(1, lower_text.count("bug") + lower_text.count("issue") + lower_text.count("problem"))
    warning_count = max(0, lower_text.count("warning"))
    suggestion_count = max(0, lower_text.count("suggestion") + lower_text.count("recommend") + lower_text.count("improve"))
    score = max(45, 100 - min(70, issue_count * 10 + warning_count * 5 + suggestion_count * 3))
    return {
        "issue_count": issue_count,
        "warning_count": warning_count,
        "suggestion_count": suggestion_count,
        "score": score,
    }




def render_copy_button(text: str, label: str = "Copy review to clipboard") -> None:
    """Render a browser-based copy button for the generated report."""
    status_id = "copy-status"
    text_literal = json.dumps(text)
    html = f"""
    <div style="display:flex;align-items:center;gap:0.75rem;flex-wrap:wrap;">
        <button
            type="button"
            onclick='navigator.clipboard.writeText({text_literal}).then(() => {{
                const status = document.getElementById("{status_id}");
                if (status) status.textContent = "Copied to clipboard.";
            }}).catch(() => {{
                const status = document.getElementById("{status_id}");
                if (status) status.textContent = "Copy failed.";
            }})'
            style="
                border:none;
                border-radius:10px;
                background: rgba(0, 255, 136, 0.12);
                color: #e8eef5;
                padding:0.65rem 1rem;
                font-weight:700;
                cursor:pointer;
                box-shadow: 0 0 16px rgba(0, 255, 136, 0.14);
            "
        >{label}</button>
        <span id="{status_id}" style="color: var(--text-muted); font-size:0.9rem;"></span>
    </div>
    """
    components.html(html, height=55)


inject_styles()
initialize_state()

# Top Navigation Bar
st.markdown(
    """
    <div class="header-container">
        <div class="header-left">
            <div class="terminal-icon">⌨️</div>
            <div>
                <div class="header-title">> AI CODE REVIEWER</div>
                <div class="header-subtitle">Intelligent code analysis with Groq AI</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Main Editor Container
st.markdown('<div class="editor-container">', unsafe_allow_html=True)

# Editor Header with Tabs and Language Selector
col1, col2 = st.columns([0.85, 0.15])

with col1:
    st.markdown(
        """
        <div class="editor-header">
            <div class="editor-tabs">
                <div class="editor-tab active">📝 Editor</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Editor Content
st.markdown('<div class="editor-content">', unsafe_allow_html=True)

# Language Selector at top-right
col1, col2 = st.columns([0.7, 0.3])

with col2:
    st.markdown("<label style='font-size: 0.85rem; color: var(--text-secondary);'>Language</label>", unsafe_allow_html=True)
    language_labels = [option["label"] for option in SUPPORTED_LANGUAGE_OPTIONS]
    default_label = st.session_state.selected_language_label
    selected_language_label = st.selectbox(
        "Programming Language",
        options=language_labels,
        index=language_labels.index(default_label),
        key="selected_language_label",
        label_visibility="collapsed",
    )
    selected_language = next(
        option["value"] for option in SUPPORTED_LANGUAGE_OPTIONS if option["label"] == selected_language_label
    )

st.markdown("")  # spacing

# Code Input Area
source_code = st.text_area(
    "Source Code",
    height=420,
    placeholder="Paste the code you want reviewed here...\n\nSupported: Python, JavaScript, TypeScript\n\nTip: Include surrounding code for better context analysis.",
    key="source_code",
    help="The AI will analyze this code for bugs, security issues, performance problems, and best practices.",
)

# Code Preview Toggle
if source_code.strip():
    with st.expander("📺 Code Preview", expanded=False):
        preview_language = code_fence_language(selected_language)
        st.code(source_code, language=preview_language)

st.markdown("</div>", unsafe_allow_html=True)

# Action Buttons
col1, col2, col3 = st.columns([0.5, 0.25, 0.25])

with col1:
    review_requested = st.button("→ REVIEW CODE", use_container_width=True, type="primary")

with col3:
    if source_code.strip():
        st.button("📋 Copy", use_container_width=True, disabled=True)

st.markdown("</div>", unsafe_allow_html=True)  # Close editor-container

# Bottom Review Analysis Panel
st.markdown(
    """
    <div style="margin-bottom: 2rem; padding: 0.75rem 0; display: flex; justify-content: space-between; align-items: center; gap: 1rem;">
        <div style="color: var(--text-secondary); font-size: 0.95rem;">AI analysis tabs for structured review categories.</div>
        <div style="display: flex; gap: 0.75rem;">
            <span style="background: rgba(0, 255, 136, 0.08); border: 1px solid rgba(0, 255, 136, 0.12); border-radius: 999px; padding: 0.5rem 0.85rem; color: var(--accent-neon);">Terminal Mode</span>
            <span style="background: rgba(0, 168, 255, 0.08); border: 1px solid rgba(0, 168, 255, 0.14); border-radius: 999px; padding: 0.5rem 0.85rem; color: var(--accent-blue);">Live Scan</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_labels = ["Bugs", "Security", "Performance", "Suggestions", "Best Practices"]
analysis_tabs = st.tabs(tab_labels)
for label, tab in zip(tab_labels, analysis_tabs):
    with tab:
        if st.session_state.latest_review:
            if label == "Bugs":
                st.write("Search for logic and runtime issues in the reviewed code.")
            elif label == "Security":
                st.write("Review the latest security notes and hardening suggestions.")
            elif label == "Performance":
                st.write("Evaluate potential optimizations and costly operations.")
            elif label == "Suggestions":
                st.write("Read actionable improvements and cleaner patterns.")
            else:
                st.write("Review best practices, naming, and style guidance.")
            st.code(st.session_state.latest_review[:400], language=None)
        else:
            st.markdown("<div style='color: var(--text-muted); padding: 1rem 0;'>Review code to populate tabbed insights here.</div>", unsafe_allow_html=True)

# Processing State
if review_requested:
    if not source_code.strip():
        st.error("❌ Please paste some source code before requesting a review.")
    elif not is_valid_code(source_code):
        st.error("❌ Please enter valid source code.")
    else:
        progress_placeholder = st.empty()
        with progress_placeholder.container():
            st.markdown(
                """
                <div style="display: flex; align-items: center; gap: 1rem; color: #00ff88;">
                    <div style="font-size: 1.5rem;">⚡</div>
                    <div>Analyzing code with AI...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        
        try:
            review_markdown = review_code(source_code, selected_language)
        except Exception as exc:
            progress_placeholder.error(f"❌ Review generation failed: {exc}")
        else:
            progress_placeholder.success("✅ Review generated successfully!")
            st.session_state.latest_review = review_markdown
            st.session_state.review_history.insert(
                0,
                {
                    "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                    "language": selected_language,
                    "review": review_markdown,
                },
            )
            st.session_state.review_history = st.session_state.review_history[:10]
            st.rerun()

# Review Results Display
if st.session_state.latest_review:
    st.markdown('<div class="review-container">', unsafe_allow_html=True)
    
    st.markdown(
        '<div class="review-header">✨ AI Review Results</div>',
        unsafe_allow_html=True,
    )
    insights = extract_review_insights(st.session_state.latest_review)
    st.markdown(
        f"""
        <div style='display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1rem; margin-bottom: 1.5rem;'>
            <div style='background: rgba(0, 255, 136, 0.08); border: 1px solid rgba(0, 255, 136, 0.15); border-radius: 14px; padding: 1rem;'>
                <div style='font-size: 0.8rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em;'>Issue Count</div>
                <div style='font-size: 1.85rem; font-weight: 700; color: var(--accent-neon);'>{insights['issue_count']}</div>
            </div>
            <div style='background: rgba(0, 168, 255, 0.08); border: 1px solid rgba(0, 168, 255, 0.15); border-radius: 14px; padding: 1rem;'>
                <div style='font-size: 0.8rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em;'>Warnings</div>
                <div style='font-size: 1.85rem; font-weight: 700; color: var(--accent-blue);'>{insights['warning_count']}</div>
            </div>
            <div style='background: rgba(0, 255, 136, 0.05); border: 1px solid rgba(0, 255, 136, 0.12); border-radius: 14px; padding: 1rem;'>
                <div style='font-size: 0.8rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em;'>Suggestions</div>
                <div style='font-size: 1.85rem; font-weight: 700; color: var(--accent-neon);'>{insights['suggestion_count']}</div>
            </div>
            <div style='background: rgba(10, 14, 39, 0.85); border: 1px solid rgba(0, 255, 136, 0.12); border-radius: 14px; padding: 1rem;'>
                <div style='font-size: 0.8rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.08em;'>Score</div>
                <div style='font-size: 1.85rem; font-weight: 700; color: var(--accent-neon);'>{insights['score']}%</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    review_text = st.session_state.latest_review
    if "already clean and well optimized" in review_text.lower():
        st.success("✅ **Code quality is excellent!** No major improvements needed.")
    
    st.markdown(
        f'<div class="review-content">{review_text}</div>',
        unsafe_allow_html=True,
    )
    
    st.markdown('<div style="margin-top: 1.5rem;"></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        render_copy_button(st.session_state.latest_review, "📋 Copy to Clipboard")
    with col2:
        st.download_button(
            label="⬇️ Download Report",
            data=st.session_state.latest_review,
            file_name="code_review.md",
            mime="text/markdown",
            use_container_width=True,
        )
    
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.markdown(
        """
        <div style="background: rgba(0, 168, 255, 0.08); border: 1px solid rgba(0, 168, 255, 0.2); border-radius: 12px; padding: 2rem; text-align: center; margin-top: 2rem;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">🚀</div>
            <div style="color: var(--accent-blue); font-weight: 600; font-size: 1.05rem;">Ready to Review</div>
            <div style="color: var(--text-muted); margin-top: 0.5rem;">Paste your code above and click "REVIEW CODE" to get started</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Review History Section
with st.expander("📚 Review History", expanded=False):
    if st.session_state.review_history:
        for idx, item in enumerate(st.session_state.review_history):
            st.markdown(
                f"""
                <div style="background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: 10px; padding: 1rem; margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                        <span style="color: var(--accent-neon); font-weight: 700;">Review #{len(st.session_state.review_history) - idx}</span>
                        <span style="color: var(--text-muted); font-size: 0.9rem;">{item['timestamp']}</span>
                    </div>
                    <div style="color: var(--text-secondary); font-size: 0.9rem; margin-bottom: 0.75rem;">Language: <strong>{item['language']}</strong></div>
                    <div style="color: var(--text-primary); font-size: 0.95rem; line-height: 1.6; max-height: 200px; overflow: auto;">{item['review'][:300]}...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No reviews yet. Start by pasting code and clicking Review Code!")

