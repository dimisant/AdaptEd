import streamlit as st
from core.parser import parse_upload, parse_text
from core.adapter import adapt_test
from core.image_handler import contextualize_images
from core.renderer import render_pdf
from core.styles import inject_styles, setup_sidebar, hero, step_header, card

st.set_page_config(page_title="AdaptEd — Test Adapter", page_icon="📚", layout="wide")
inject_styles()
setup_sidebar()

# --- Hero ---
hero(
    title="Test Adapter",
    subtitle="Upload a test or paste its content, select conditions, and get an adapted version "
    "formatted with research-backed accommodations.",
)

# =========================================================================
# Step 1: Input
# =========================================================================
step_header(1, "Upload or Paste Your Test")

input_method = st.radio(
    "How would you like to provide the test?",
    ["Upload a file (PDF, Word, Image, ZIP, or TXT)", "Paste text directly"],
    horizontal=True,
    label_visibility="collapsed",
)

parsed_test = None

if input_method == "Upload a file (PDF, Word, Image, ZIP, or TXT)":
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "txt", "jpg", "jpeg", "png", "webp", "zip"],
        help="Supported: PDF, Word, images (JPG, PNG, WebP), ZIP archives, and plain text.",
    )
    if uploaded_file:
        fname = uploaded_file.name.lower()
        is_image = fname.endswith((".jpg", ".jpeg", ".png", ".webp"))
        is_zip = fname.endswith(".zip")
        if is_image:
            spinner_msg = "Reading test from image with Claude Vision..."
        elif is_zip:
            spinner_msg = "Extracting and processing files from ZIP..."
        else:
            spinner_msg = "Extracting content from file..."
        with st.spinner(spinner_msg):
            try:
                api_key = st.session_state.get("api_key", "")
                parsed_test = parse_upload(uploaded_file, api_key=api_key)
                cols = st.columns(3)
                with cols[0]:
                    st.metric("Characters", f"{len(parsed_test.raw_text):,}")
                with cols[1]:
                    st.metric("Images", str(len(parsed_test.images)))
                with cols[2]:
                    label = "Files" if is_zip else "Pages"
                    st.metric(label, str(parsed_test.metadata.get("page_count", 1)))
                if is_image:
                    st.success("Test content extracted from image successfully.")
                elif is_zip:
                    n = parsed_test.metadata.get("files_processed", 0)
                    st.success(f"Processed {n} file(s) from ZIP archive.")
            except Exception as e:
                st.error(f"Could not read the file: {e}")
else:
    text_input = st.text_area(
        "Paste your test content here",
        height=250,
        placeholder="Paste the full test text here — questions, instructions, everything...",
    )
    if text_input.strip():
        parsed_test = parse_text(text_input)

# Preview
if parsed_test:
    with st.expander("Preview extracted text", expanded=False):
        st.text(parsed_test.raw_text[:3000])
        if len(parsed_test.raw_text) > 3000:
            st.caption(f"... showing first 3,000 of {len(parsed_test.raw_text):,} characters")

    if parsed_test.images:
        with st.expander(f"Preview extracted images ({len(parsed_test.images)})", expanded=False):
            cols = st.columns(min(len(parsed_test.images), 4))
            for i, img in enumerate(parsed_test.images):
                with cols[i % len(cols)]:
                    st.image(img.image_bytes, caption=img.position_hint, use_container_width=True)

st.divider()

# =========================================================================
# Step 2: Select Conditions
# =========================================================================
step_header(2, "Select Conditions")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown(
        '<p style="font-family:\'Fraunces\',serif; font-weight:600; font-size:1.05rem; '
        'margin-bottom:0.3rem; color:#3D405B;">Conditions to accommodate</p>',
        unsafe_allow_html=True,
    )
    conditions = []
    c1, c2 = st.columns(2)
    with c1:
        if st.checkbox("ADHD", value=True, help="Attention-Deficit/Hyperactivity Disorder"):
            conditions.append("adhd")
    with c2:
        if st.checkbox("Dyslexia", value=False, help="Reading and decoding difficulty"):
            conditions.append("dyslexia")

with col2:
    st.markdown(
        '<p style="font-family:\'Fraunces\',serif; font-weight:600; font-size:1.05rem; '
        'margin-bottom:0.3rem; color:#3D405B;">Adaptation intensity</p>',
        unsafe_allow_html=True,
    )
    intensity = st.select_slider(
        "Intensity",
        options=["light", "standard", "maximum"],
        value="standard",
        help="Light = formatting only. Standard = rewrite + format. Maximum = simplify + full scaffolding.",
        label_visibility="collapsed",
    )

    intensity_desc = {
        "light": "Minimal formatting changes — spacing, font cues, numbering only.",
        "standard": "Rewrite instructions for clarity, chunk content, add breaks.",
        "maximum": "Simplify language while preserving rigor, add visual cues and scaffolding.",
    }
    st.caption(intensity_desc[intensity])

if not conditions:
    st.warning("Select at least one condition.")

st.divider()

# =========================================================================
# Step 3: Adapt
# =========================================================================
step_header(3, "Adapt")

api_key = st.session_state.get("api_key", "")
can_adapt = parsed_test is not None and conditions and api_key

if not api_key:
    st.warning("Enter your **Anthropic API key** in the sidebar to enable adaptation.")

col_btn, col_space = st.columns([1, 2])
with col_btn:
    adapt_clicked = st.button(
        "Adapt Test",
        type="primary",
        disabled=not can_adapt,
        use_container_width=True,
    )

if adapt_clicked:
    with st.spinner("Adapting your test — this may take 30-60 seconds..."):
        try:
            # Contextualize images if any
            image_descriptions = None
            if parsed_test.images:
                with st.status("Analyzing images with Claude Vision..."):
                    image_descriptions = contextualize_images(
                        images=parsed_test.images,
                        test_text=parsed_test.raw_text,
                        api_key=api_key,
                    )
                    st.write(f"Analyzed {len(image_descriptions)} image(s)")

            # Adapt the test
            adapted = adapt_test(
                test_text=parsed_test.raw_text,
                conditions=conditions,
                intensity=intensity,
                api_key=api_key,
                image_descriptions=image_descriptions,
            )

            st.session_state["adapted_test"] = adapted
            st.session_state["adapted_images"] = parsed_test.images

        except ValueError as e:
            st.error(f"Adaptation failed: {e}")
        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.info("Tip: If this keeps happening, try a shorter test or plain text input.")

# =========================================================================
# Step 4: Preview & Download
# =========================================================================
if "adapted_test" in st.session_state:
    adapted = st.session_state["adapted_test"]

    st.divider()
    step_header(4, "Preview & Download")

    # Changes summary
    changes = adapted.get("changes_summary", "")
    if changes:
        with st.expander("What was changed and why", expanded=True):
            st.markdown(changes)

    # Preview adapted test
    with st.expander("Preview adapted test", expanded=True):
        st.markdown(
            f'<h3 style="color:var(--teal) !important;">{adapted.get("title", "Adapted Test")}</h3>',
            unsafe_allow_html=True,
        )

        instructions = adapted.get("instructions", "")
        if instructions:
            st.markdown(f"""
            <div class="adapted-card adapted-card-teal" style="padding:1.2rem; margin-bottom:1rem;">
                <p style="margin:0;">{instructions}</p>
            </div>
            """, unsafe_allow_html=True)

        for q in adapted.get("questions", []):
            sections = adapted.get("sections", [])
            section_idx = q.get("section_index", 0)

            if section_idx < len(sections):
                section = sections[section_idx]
                color = section.get("color_code", "#3D405B")
                st.markdown(
                    f'<span class="badge" style="background:{color}15; color:{color}; margin-bottom:0.5rem;">'
                    f'{section["title"]}</span>',
                    unsafe_allow_html=True,
                )

            st.markdown(f"**Question {q['number']}.** {q['question_text']}")

            if q.get("answer_space_type") == "multiple_choice":
                for opt in q.get("answer_options", []):
                    st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;○ {opt}")

            if q.get("break_suggestion_after"):
                st.markdown("""
                <div class="adapted-card adapted-card-sage" style="padding:0.8rem 1.2rem; margin:0.5rem 0;">
                    <p style="margin:0;">☕ <strong>You can take a break here if you need one.</strong>
                    Stretch, breathe, come back when ready.</p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")

    # Teacher guide
    teacher_guide = adapted.get("teacher_guide", "")
    if teacher_guide:
        with st.expander("Teacher Guide"):
            st.markdown(teacher_guide)

    # Download
    st.markdown("")
    settings = st.session_state.get("adapted_settings", {})
    images = st.session_state.get("adapted_images", [])

    try:
        pdf_bytes = render_pdf(adapted, images=images, settings=settings)

        col_dl, col_space = st.columns([1, 2])
        with col_dl:
            st.download_button(
                label="Download Adapted Test (PDF)",
                data=pdf_bytes,
                file_name="adapted_test.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
    except Exception as e:
        st.error(f"Could not generate PDF: {e}")
        st.info("You can still copy the adapted text from the preview above.")
