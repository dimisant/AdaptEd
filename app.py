import streamlit as st
from core.styles import inject_styles, setup_sidebar, hero, feature_card, stat_card

st.set_page_config(
    page_title="AdaptEd",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()
setup_sidebar()

# --- Hero ---
hero(
    title="Make every test accessible",
    subtitle="Upload a test, select conditions, and download an adapted version — "
    "formatted with evidence-based accommodations for ADHD and Dyslexia.",
    accent_word="for every student.",
)

# --- How it works ---
st.markdown("")  # spacer

cols = st.columns(4)
features = [
    ("📖", "Learn", "Browse research-backed best practices for neurodivergent students"),
    ("📄", "Upload", "Bring your test as PDF, Word, or paste text directly"),
    ("🧠", "Adapt", "AI restructures the test using evidence-based accommodations"),
    ("📥", "Download", "Get an accessible, print-ready PDF with teacher guide"),
]
for i, (icon, title, desc) in enumerate(features):
    with cols[i]:
        st.markdown(
            feature_card(icon, title, desc),
            unsafe_allow_html=True,
        )

st.markdown("")  # spacer

# --- Stats ---
st.markdown(
    '<h2 style="text-align:center; margin-bottom:0.2rem;">Why this matters</h2>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p style="text-align:center; color:#8A8580; margin-bottom:1.5rem;">'
    "Neurodivergent conditions are common — and often overlap.</p>",
    unsafe_allow_html=True,
)

cols = st.columns(4)
stats = [
    ("5-7%", "of children have ADHD", "var(--teal)"),
    ("5-10%", "have Dyslexia", "var(--terracotta)"),
    ("25-40%", "ADHD + Dyslexia overlap", "var(--slate)"),
    ("60%", "have co-occurring conditions", "var(--sage)"),
]
for i, (num, label, color) in enumerate(stats):
    with cols[i]:
        st.markdown(stat_card(num, label, color), unsafe_allow_html=True)

st.markdown("")  # spacer

# --- CTA cards ---
col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    <div class="adapted-card adapted-card-teal animate-in animate-in-delay-2">
        <h3 style="margin-top:0; color: #1B6B5A !important;">New here?</h3>
        <p style="margin-bottom:0;">Start with the <strong>Home</strong> page to explore
        evidence-based strategies for teaching neurodivergent students.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="adapted-card adapted-card-terracotta animate-in animate-in-delay-3">
        <h3 style="margin-top:0; color: #E07A5F !important;">Ready to adapt?</h3>
        <p style="margin-bottom:0;">Head to the <strong>Test Adapter</strong> page to upload
        your test and generate an accessible version.</p>
    </div>
    """, unsafe_allow_html=True)
