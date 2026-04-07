"""
Shared style injection for all pages.
"""

import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Google Fonts must be loaded via <link>, not CSS @import inside <style>
FONT_LINK = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;0,9..144,500;'
    '0,9..144,600;0,9..144,700;0,9..144,800;1,9..144,400'
    '&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400'
    '&display=swap" rel="stylesheet">'
)


def inject_styles():
    """Load and inject the custom CSS + font link into the Streamlit page."""
    css_path = Path(__file__).parent.parent / "assets" / "styles.css"
    css = css_path.read_text()
    # Inject font <link> separately from <style> so the browser fetches fonts reliably
    st.markdown(FONT_LINK, unsafe_allow_html=True)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def setup_sidebar():
    """Render the shared sidebar with branding and API key input."""
    with st.sidebar:
        st.markdown("""
        <div style="padding: 0.5rem 0 1rem 0;">
            <span style="font-family: 'Fraunces', serif; font-size: 1.8rem; font-weight: 700; color: #FFFFFF;">
                Adapt<span style="color: #E07A5F;">Ed</span>
            </span>
            <br>
            <span style="font-family: 'DM Sans', sans-serif; font-size: 0.85rem; color: rgba(255,255,255,0.6); letter-spacing: 0.05em; text-transform: uppercase;">
                Accessible Test Adaptation
            </span>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        api_key = st.text_input(
            "Anthropic API Key",
            type="password",
            value=os.getenv("ANTHROPIC_API_KEY", ""),
            help="Enter your Anthropic API key, or set ANTHROPIC_API_KEY in a .env file.",
        )
        if api_key:
            st.session_state["api_key"] = api_key
            st.success("API key connected", icon="✅")
        else:
            st.warning("Add your API key to use the Test Adapter.")

        st.divider()
        st.markdown(
            '<span style="font-size:0.85rem; color:rgba(255,255,255,0.5);">'
            "Built on evidence-based research for ADHD & Dyslexia accommodations."
            "</span>",
            unsafe_allow_html=True,
        )


def hero(title: str, subtitle: str, accent_word: str = ""):
    """Render a compact hero banner."""
    accent_html = f' <span class="accent">{accent_word}</span>' if accent_word else ""
    st.markdown(f"""
    <div class="hero">
        <h1>{title}{accent_html}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def step_header(number: int, title: str):
    """Render a numbered step header."""
    st.markdown(f"""
    <div class="step-indicator">
        <span class="step-number">{number}</span>
        <span class="step-title">{title}</span>
    </div>
    """, unsafe_allow_html=True)


def card(content: str, variant: str = "", extra_class: str = ""):
    """Render a styled card. Variants: teal, terracotta, gold, sage."""
    cls = "adapted-card"
    if variant:
        cls += f" adapted-card-{variant}"
    if extra_class:
        cls += f" {extra_class}"
    st.markdown(f'<div class="{cls}">{content}</div>', unsafe_allow_html=True)


def badge(text: str, variant: str = "teal"):
    """Render an inline badge."""
    return f'<span class="badge badge-{variant}">{text}</span>'


def stat_card(number: str, label: str, color: str = "var(--teal)"):
    """Render a stat card."""
    return f"""
    <div class="stat-card">
        <div class="stat-number" style="color: {color}">{number}</div>
        <div class="stat-label">{label}</div>
    </div>
    """


def feature_card(icon: str, title: str, description: str):
    """Render a feature card."""
    return f"""
    <div class="adapted-card" style="text-align:center; padding:1.8rem 1.5rem;">
        <span class="feature-icon">{icon}</span>
        <div class="feature-title">{title}</div>
        <div class="feature-desc">{description}</div>
    </div>
    """
