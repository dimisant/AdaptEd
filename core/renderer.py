"""
Generate accessible PDF output from an adapted test using ReportLab.
"""

import io
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch, mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as RLImage,
    PageBreak,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage
from core.parser import ExtractedImage


# Default settings matching research recommendations
DEFAULT_SETTINGS = {
    "font_family": "Helvetica",
    "font_size": 14,
    "line_height": 1.5,
    "letter_spacing": 1,
    "background_color": "#FFF8F0",
    "answer_space_lines": 4,
    "break_frequency": 6,
}

# Section colors for visual separation
SECTION_COLORS = [
    "#4A90D9",  # Blue
    "#50B86C",  # Green
    "#E8913A",  # Orange
    "#9B59B6",  # Purple
    "#E74C3C",  # Red
    "#1ABC9C",  # Teal
]


def render_pdf(
    adapted_test: dict,
    images: list[ExtractedImage] | None = None,
    settings: dict | None = None,
) -> bytes:
    """Generate an accessible PDF from an adapted test dict.

    Returns PDF file content as bytes.
    """
    settings = {**DEFAULT_SETTINGS, **(settings or {})}
    images = images or []

    buffer = io.BytesIO()
    bg_color = HexColor(settings["background_color"])

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    # Build styles
    styles = _build_styles(settings)
    story = []

    # Title
    title = adapted_test.get("title", "Adapted Test")
    story.append(Paragraph(title, styles["title"]))
    story.append(Spacer(1, 12))

    # Instructions
    instructions = adapted_test.get("instructions", "")
    if instructions:
        story.append(Paragraph("Instructions", styles["section_header"]))
        story.append(Spacer(1, 6))
        for line in instructions.split("\n"):
            if line.strip():
                story.append(Paragraph(_format_text(line), styles["instruction"]))
                story.append(Spacer(1, 4))
        story.append(Spacer(1, 12))

    # Questions
    sections = adapted_test.get("sections", [])
    questions = adapted_test.get("questions", [])
    current_section = -1

    for q in questions:
        section_idx = q.get("section_index", 0)

        # Section header if new section
        if section_idx != current_section and section_idx < len(sections):
            current_section = section_idx
            section = sections[section_idx]
            color = section.get("color_code", SECTION_COLORS[section_idx % len(SECTION_COLORS)])
            story.append(Spacer(1, 16))
            story.append(Paragraph(
                f'<font color="{color}">{_sanitize(section["title"])}</font>',
                styles["section_header"],
            ))
            story.append(Spacer(1, 8))

        # Question number and text
        q_num = q.get("number", "")
        q_text = q.get("question_text", "")
        q_text = _format_text(q_text)

        story.append(Paragraph(
            f'<b>Question {q_num}.</b>  {q_text}',
            styles["question"],
        ))
        story.append(Spacer(1, 6))

        # Images for this question — skip full-page source photos
        img_ids = q.get("image_ids", [])
        for img_id in img_ids:
            if img_id < len(images):
                img = images[img_id]
                # Skip images that are full-page photos of the original test
                # (these are the uploaded source images, not question-specific figures)
                if img.position_hint.startswith("uploaded_test_image"):
                    continue
                img_flowable = _make_image_flowable(img)
                if img_flowable:
                    story.append(img_flowable)
                    story.append(Spacer(1, 6))

        # Multiple choice options
        answer_type = q.get("answer_space_type", "lines")
        options = q.get("answer_options", [])

        if answer_type == "multiple_choice" and options:
            for opt in options:
                story.append(Paragraph(
                    f'&nbsp;&nbsp;&nbsp;&nbsp;○&nbsp;&nbsp;{_format_text(opt)}',
                    styles["option"],
                ))
                story.append(Spacer(1, 3))
        elif answer_type == "box":
            # Draw an answer box
            story.append(_make_answer_box(settings))
        else:
            # Draw answer lines
            for _ in range(settings["answer_space_lines"]):
                story.append(Spacer(1, 4))
                story.append(Paragraph(
                    "_" * 70,
                    styles["answer_line"],
                ))

        story.append(Spacer(1, 12))

        # Break suggestion
        if q.get("break_suggestion_after"):
            story.append(_make_break_callout(styles))
            story.append(Spacer(1, 12))

    # Teacher guide at the end
    teacher_guide = adapted_test.get("teacher_guide", "")
    if teacher_guide:
        story.append(PageBreak())
        story.append(Paragraph("Teacher Guide", styles["title"]))
        story.append(Spacer(1, 8))
        for line in teacher_guide.split("\n"):
            if line.strip():
                story.append(Paragraph(_format_text(line), styles["body"]))
                story.append(Spacer(1, 4))

    # Build PDF with background color
    doc.build(story, onFirstPage=lambda c, d: _draw_background(c, d, bg_color),
              onLaterPages=lambda c, d: _draw_background(c, d, bg_color))

    return buffer.getvalue()


def _build_styles(settings: dict) -> dict:
    """Create paragraph styles based on user settings."""
    font = settings["font_family"]
    size = settings["font_size"]
    leading = size * settings["line_height"]

    base = ParagraphStyle(
        "base",
        fontName=font,
        fontSize=size,
        leading=leading,
        alignment=TA_LEFT,
        textColor=HexColor("#2C2C2C"),
        spaceAfter=4,
    )

    return {
        "title": ParagraphStyle(
            "title", parent=base, fontSize=size + 8, leading=(size + 8) * 1.3,
            fontName=f"{font}-Bold" if font == "Helvetica" else font,
            spaceAfter=8,
        ),
        "section_header": ParagraphStyle(
            "section_header", parent=base, fontSize=size + 4,
            leading=(size + 4) * 1.3,
            fontName=f"{font}-Bold" if font == "Helvetica" else font,
            spaceAfter=6,
        ),
        "instruction": ParagraphStyle(
            "instruction", parent=base, fontSize=size,
            backColor=HexColor("#F0EDE6"), leftIndent=12, rightIndent=12,
            spaceBefore=2, spaceAfter=2, borderPadding=6,
        ),
        "question": ParagraphStyle(
            "question", parent=base, fontSize=size, leading=leading,
        ),
        "option": ParagraphStyle(
            "option", parent=base, fontSize=size, leading=leading,
            leftIndent=24,
        ),
        "answer_line": ParagraphStyle(
            "answer_line", parent=base, fontSize=8,
            textColor=HexColor("#CCCCCC"),
        ),
        "body": ParagraphStyle(
            "body", parent=base, fontSize=size - 1, leading=(size - 1) * settings["line_height"],
        ),
        "break_callout": ParagraphStyle(
            "break_callout", parent=base, fontSize=size,
            backColor=HexColor("#E8F5E9"),
            leftIndent=12, rightIndent=12,
            borderPadding=8,
            alignment=TA_LEFT,
        ),
    }


def _make_break_callout(styles: dict) -> Paragraph:
    """Create a styled break suggestion box."""
    return Paragraph(
        "☕ <b>You can take a break here if you need one.</b> "
        "Stretch, take a deep breath, and come back when you are ready.",
        styles["break_callout"],
    )


def _make_answer_box(settings: dict) -> Table:
    """Create an empty answer box."""
    height = settings["answer_space_lines"] * 20
    t = Table([[""]],
              colWidths=[6.5 * inch],
              rowHeights=[height])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, HexColor("#CCCCCC")),
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#FFFFFF")),
    ]))
    return t


def _make_image_flowable(extracted_image: ExtractedImage, max_width: float = 4 * inch) -> RLImage | None:
    """Convert an ExtractedImage to a ReportLab Image flowable."""
    try:
        img_buffer = io.BytesIO(extracted_image.image_bytes)
        pil_img = PILImage.open(img_buffer)

        # Resize if needed
        w, h = pil_img.size
        if w > 500:
            ratio = 500 / w
            w = 500
            h = int(h * ratio)
            pil_img = pil_img.resize((w, h), PILImage.LANCZOS)

        # Convert to bytes for reportlab
        out_buffer = io.BytesIO()
        pil_img.save(out_buffer, format="PNG")
        out_buffer.seek(0)

        # Scale to fit page width
        aspect = h / w
        display_width = min(max_width, w)
        display_height = display_width * aspect

        return RLImage(out_buffer, width=display_width, height=display_height)
    except Exception:
        return None


def _draw_background(canvas, doc, bg_color):
    """Draw the background color on each page."""
    canvas.saveState()
    canvas.setFillColor(bg_color)
    canvas.rect(0, 0, letter[0], letter[1], fill=True, stroke=False)
    canvas.restoreState()


def _sanitize(text: str) -> str:
    """Escape XML special characters for ReportLab Paragraph."""
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    return text


def _format_text(text: str) -> str:
    """Convert text with markdown or HTML bold markers into ReportLab-safe XML.

    Handles:
    - **bold** markdown syntax
    - <b>bold</b> HTML tags from Claude
    - Markdown headings (## / ###) converted to bold
    - Escapes all other special XML characters
    """
    # First, normalize <b>...</b> HTML tags to **...** markdown
    text = re.sub(r'<b>(.*?)</b>', r'**\1**', text)
    # Strip markdown heading markers and make them bold
    text = re.sub(r'^#{1,4}\s+(.+)', r'**\1**', text)

    # Now split on **bold** markers, sanitize non-bold parts, wrap bold in <b>
    parts = re.split(r'(\*\*.*?\*\*)', text)
    result = []
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            inner = part[2:-2]
            result.append(f"<b>{_sanitize(inner)}</b>")
        else:
            result.append(_sanitize(part))
    return "".join(result)
