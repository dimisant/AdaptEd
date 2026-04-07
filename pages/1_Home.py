import streamlit as st
from core.styles import inject_styles, setup_sidebar, hero, card, badge

st.set_page_config(page_title="AdaptEd — Best Practices", page_icon="📚", layout="wide")
inject_styles()
setup_sidebar()

# --- Hero ---
hero(
    title="Best Practices",
    subtitle="Evidence-based strategies for adapting assessments and classroom materials. "
    "Summarized from current research so you can make informed decisions.",
    accent_word="for neurodivergent students.",
)

# =========================================================================
# ADHD
# =========================================================================
st.markdown(f"""
<div style="display:flex; align-items:center; gap:0.8rem; margin-bottom:0.5rem;">
    <h2 style="margin:0 !important;">ADHD</h2>
    {badge("Attention-Deficit / Hyperactivity", "teal")}
</div>
""", unsafe_allow_html=True)

st.markdown("""
ADHD affects **5-7%** of school-age children worldwide. Students with ADHD often
struggle with sustained attention, working memory, and executive function — not with
intelligence or effort. The right accommodations remove unnecessary barriers without
changing what is being assessed.
""")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="adapted-card adapted-card-teal animate-in">
        <h3 style="margin-top:0; color: #1B6B5A !important;">What Actually Helps</h3>
        <p style="font-size:0.88rem; color:#8A8580; margin-bottom:0.8rem;">Evidence-based accommodations</p>
        <ul style="padding-left:1.2rem;">
            <li><strong>Read-aloud support</strong> — strongest research backing, especially for younger students</li>
            <li><strong>Strategic breaks</strong> — students who take short breaks show significantly larger score gains</li>
            <li><strong>One question per section</strong> — clear visual separation reduces cognitive load</li>
            <li><strong>Bold key instructions</strong> — so students don't miss words like "circle" or "choose TWO"</li>
            <li><strong>Explicit numbering</strong> — never rely on implicit ordering</li>
            <li><strong>Short text chunks</strong> — max 2-3 sentence paragraphs</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="adapted-card adapted-card-gold animate-in animate-in-delay-1">
        <h3 style="margin-top:0; color: #B8860B !important;">Classroom Strategies</h3>
        <p style="font-size:0.88rem; color:#8A8580; margin-bottom:0.8rem;">Practical tips for teachers</p>
        <ul style="padding-left:1.2rem;">
            <li>Provide <strong>advance notice</strong> of test format</li>
            <li><strong>Normalize accommodations</strong> by offering them to the whole class (UDL)</li>
            <li>Teach students <strong>how</strong> to use accommodations before the real test</li>
            <li>Reduce <strong>visual clutter</strong> — fewer decorative images, more white space</li>
            <li>Use <strong>consistent formatting</strong> across all assessments</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="adapted-card animate-in animate-in-delay-2" style="background: #FFF7F4; border-left: 4px solid #E07A5F; margin-top:0.5rem;">
    <p style="margin:0;"><strong style="color:#E07A5F;">Common misconception:</strong>
    Extended time alone does <strong>not</strong> reliably improve performance for ADHD students
    unless they have been explicitly taught how to use extra time strategically.</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# =========================================================================
# Dyslexia
# =========================================================================
st.markdown(f"""
<div style="display:flex; align-items:center; gap:0.8rem; margin-bottom:0.5rem;">
    <h2 style="margin:0 !important;">Dyslexia</h2>
    {badge("Reading & Decoding", "terracotta")}
</div>
""", unsafe_allow_html=True)

st.markdown("""
Dyslexia affects **5-10%** of the population and frequently co-occurs with ADHD
(25-40% overlap). It impacts reading fluency, decoding, and spelling — not
comprehension or reasoning ability. Formatting changes can dramatically reduce the
effort a dyslexic student spends on *reading* the test, freeing cognitive resources
for *answering* it.
""")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="adapted-card adapted-card-terracotta animate-in">
        <h3 style="margin-top:0; color: #E07A5F !important;">Font & Text</h3>
        <ul style="padding-left:1.2rem; font-size:0.95rem;">
            <li><strong>Sans-serif fonts</strong>: Arial, Verdana, Lexend</li>
            <li>Minimum <strong>14pt</strong> font size</li>
            <li><strong>1.5x line height</strong> — most impactful change</li>
            <li>Generous <strong>letter spacing</strong></li>
            <li><strong>Never</strong> use italics</li>
            <li><strong>Left-aligned</strong> only</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="adapted-card adapted-card-sage animate-in animate-in-delay-1">
        <h3 style="margin-top:0; color: #3D7A5A !important;">Layout & Structure</h3>
        <ul style="padding-left:1.2rem; font-size:0.95rem;">
            <li>Short paragraphs + <strong>bullet points</strong></li>
            <li>Clear <strong>headings</strong> for every section</li>
            <li>Generous <strong>white space</strong> (20pt+)</li>
            <li><strong>Cream background</strong> reduces visual stress</li>
            <li>Adequate <strong>answer space</strong></li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="adapted-card adapted-card-gold animate-in animate-in-delay-2">
        <h3 style="margin-top:0; color: #B8860B !important;">Language</h3>
        <ul style="padding-left:1.2rem; font-size:0.95rem;">
            <li>Sentences <strong>under 15 words</strong></li>
            <li><strong>Simpler synonyms</strong> where possible</li>
            <li><strong>Spell out</strong> all abbreviations</li>
            <li>Use <strong>bullet points</strong> over dense text</li>
            <li>Add <strong>context clues</strong> where helpful</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# =========================================================================
# Comorbidity
# =========================================================================
st.markdown(f"""
<div style="display:flex; align-items:center; gap:0.8rem; margin-bottom:0.5rem;">
    <h2 style="margin:0 !important;">Understanding Comorbidity</h2>
    {badge("Overlapping Conditions", "sage")}
</div>
""", unsafe_allow_html=True)

st.markdown("Neurodevelopmental conditions rarely occur in isolation:")

st.markdown("""
| Condition Pair | Overlap Rate |
|---|---|
| ADHD + Dyslexia | 25-40% |
| Dyslexia + Dyscalculia | ~26% |
| Dyslexia + Anxiety | Significantly elevated |
| ADHD + Autism Spectrum | Common co-occurrence |
""")

st.markdown("""
<div class="adapted-card adapted-card-teal" style="margin-top:1rem;">
    <p style="margin:0;"><strong>What this means for teachers:</strong>
    When adapting a test for one condition, consider whether the student may also
    benefit from accommodations for a co-occurring condition.
    AdaptEd lets you select multiple conditions so accommodations are combined intelligently.</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# =========================================================================
# UDL
# =========================================================================
st.header("Universal Design for Learning (UDL)")

st.markdown("""
UDL shifts the mindset from **reactive accommodation** ("this student needs special help")
to **proactive design** ("let's design for everyone from the start").
""")

cols = st.columns(3)
principles = [
    ("🎨", "Representation", "Present information in multiple formats — text, images, and audio."),
    ("✍️", "Action & Expression", "Let students demonstrate knowledge in varied ways — written, oral, or project-based."),
    ("💡", "Engagement", "Offer choices in how students interact with material."),
]
for i, (icon, title, desc) in enumerate(principles):
    with cols[i]:
        st.markdown(f"""
        <div class="adapted-card animate-in animate-in-delay-{i+1}" style="text-align:center; padding:1.8rem;">
            <span style="font-size:2.2rem; display:block; margin-bottom:0.5rem;">{icon}</span>
            <div class="feature-title">{title}</div>
            <div class="feature-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("")

st.markdown("""
> *"When you design for the edges, you improve the experience for everyone."*
""")

st.divider()

# =========================================================================
# How to Introduce Accommodations
# =========================================================================
st.header("How to Introduce Accommodations to Students")

steps = [
    ("Normalize it", 'Frame adapted tests as "a different version" rather than "an easier version." Better yet, offer the adapted format to the whole class.'),
    ("Practice first", "Give students a low-stakes practice test in the adapted format before using it for a real assessment."),
    ("Explain the changes", '"I made the questions bigger and added more space so it\'s easier to focus on one question at a time."'),
    ("Ask for feedback", 'Students know what helps them. After the first adapted test, ask: "Was this format better? What would you change?"'),
    ("Be consistent", "Once you find a format that works, use it every time. Consistency reduces anxiety."),
]

for i, (title, desc) in enumerate(steps):
    colors = ["teal", "terracotta", "sage", "gold", "teal"]
    st.markdown(f"""
    <div class="adapted-card adapted-card-{colors[i]} animate-in animate-in-delay-{(i % 4) + 1}" style="margin-bottom:0.8rem;">
        <strong style="font-family:'Fraunces',serif; font-size:1.1rem;">{i+1}. {title}</strong>
        <p style="margin:0.3rem 0 0 0;">{desc}</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()
st.caption(
    "Sources: PMC (Academic Testing Accommodations for ADHD), EdWeek, JAACAP, "
    "Cornell Center for Teaching Innovation, Understood.org, Forbrain, "
    "Dyslexia Reading Well, Opensource.com. See README for full references."
)
