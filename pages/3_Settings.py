import streamlit as st
from core.styles import inject_styles, setup_sidebar, hero

st.set_page_config(page_title="AdaptEd — Settings", page_icon="📚", layout="wide")
inject_styles()
setup_sidebar()

hero(
    title="Settings",
    subtitle="Customize how adapted tests are formatted. These settings apply when generating the PDF output.",
)

# Initialize settings
if "adapted_settings" not in st.session_state:
    st.session_state["adapted_settings"] = {}

settings = st.session_state["adapted_settings"]

# =========================================================================
# Font & Text
# =========================================================================
st.markdown("""
<div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.5rem;">
    <span style="font-size:1.5rem;">Aa</span>
    <h2 style="margin:0 !important;">Font & Text</h2>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    font = st.selectbox(
        "Font family",
        ["Helvetica", "Courier"],
        index=0,
        help="Sans-serif fonts like Helvetica are recommended for dyslexia.",
    )
    settings["font_family"] = font

    font_size = st.slider(
        "Font size (pt)",
        min_value=10,
        max_value=24,
        value=settings.get("font_size", 14),
        help="Research recommends at least 14pt. 16pt is ideal for dyslexia.",
    )
    settings["font_size"] = font_size

with col2:
    line_height = st.slider(
        "Line height multiplier",
        min_value=1.0,
        max_value=2.5,
        value=settings.get("line_height", 1.5),
        step=0.1,
        help="1.5x is the most impactful spacing change for dyslexia.",
    )
    settings["line_height"] = line_height

    letter_spacing = st.slider(
        "Extra letter spacing (px)",
        min_value=0,
        max_value=3,
        value=settings.get("letter_spacing", 1),
        help="Slight extra spacing helps with letter discrimination.",
    )
    settings["letter_spacing"] = letter_spacing

st.divider()

# =========================================================================
# Layout & Colors
# =========================================================================
st.markdown("""
<div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.5rem;">
    <span style="font-size:1.5rem;">🎨</span>
    <h2 style="margin:0 !important;">Layout & Colors</h2>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    bg_color = st.color_picker(
        "Background color",
        value=settings.get("background_color", "#FFF8F0"),
        help="Cream/off-white reduces visual stress compared to bright white.",
    )
    settings["background_color"] = bg_color

with col2:
    answer_lines = st.slider(
        "Answer space (number of lines)",
        min_value=2,
        max_value=10,
        value=settings.get("answer_space_lines", 4),
        help="How many lines of space for written answers.",
    )
    settings["answer_space_lines"] = answer_lines

st.divider()

# =========================================================================
# Behavior
# =========================================================================
st.markdown("""
<div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.5rem;">
    <span style="font-size:1.5rem;">⚙️</span>
    <h2 style="margin:0 !important;">Behavior</h2>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    break_freq = st.slider(
        "Suggest breaks every N questions",
        min_value=3,
        max_value=15,
        value=settings.get("break_frequency", 6),
        help="How often to insert break suggestions in the adapted test.",
    )
    settings["break_frequency"] = break_freq

with col2:
    read_aloud = st.toggle(
        "Include read-aloud markers",
        value=settings.get("read_aloud_markers", True),
        help='Adds "[Read aloud]" markers before passages.',
    )
    settings["read_aloud_markers"] = read_aloud

st.session_state["adapted_settings"] = settings

st.divider()

# =========================================================================
# Live Preview
# =========================================================================
st.markdown("""
<div style="display:flex; align-items:center; gap:0.6rem; margin-bottom:0.5rem;">
    <span style="font-size:1.5rem;">👁️</span>
    <h2 style="margin:0 !important;">Live Preview</h2>
</div>
""", unsafe_allow_html=True)

import streamlit.components.v1 as components

preview_bg = settings.get("background_color", "#FFF8F0")
preview_font_size = settings.get("font_size", 14)
preview_line_height = settings.get("line_height", 1.5)
preview_letter_spacing = settings.get("letter_spacing", 1)
preview_title_size = preview_font_size + 4

preview_html = f"""
<html><body style="margin:0; background:transparent;">
<div style="
    background: {preview_bg};
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    border: 1px solid rgba(0,0,0,0.06);
    max-width: 600px;
    font-family: {font}, sans-serif;
    font-size: {preview_font_size}pt;
    line-height: {preview_line_height};
    letter-spacing: {preview_letter_spacing}px;
    color: #2D2A26;
">
    <p style="
        font-weight: 700;
        font-size: {preview_title_size}pt;
        margin-bottom: 0.8rem;
        color: #3D405B;
        font-family: 'Fraunces', serif;
    ">Sample Adapted Test</p>

    <div style="
        background: #E6F3EF;
        border-left: 4px solid #1B6B5A;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 1rem;
    ">
        <strong>Read each question carefully.</strong> Take your time.
    </div>

    <p><strong>Question 1.</strong> What is the capital of France?</p>

    <p style="padding-left: 1.5rem;">
        ○&nbsp;&nbsp;London<br>
        ○&nbsp;&nbsp;Paris<br>
        ○&nbsp;&nbsp;Berlin<br>
        ○&nbsp;&nbsp;Madrid
    </p>

    <div style="
        background: #D4E8DC;
        border-left: 4px solid #81B29A;
        padding: 0.6rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-top: 1rem;
    ">
        ☕ <strong>Take a break here if you need one.</strong>
    </div>
</div>
</body></html>
"""

components.html(preview_html, height=420, scrolling=False)

st.markdown("")
st.success("Settings are saved automatically and will apply to your next adaptation.", icon="✅")
