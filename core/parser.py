"""
Extract text and images from uploaded files (PDF, DOCX, or plain text).
"""

from dataclasses import dataclass, field
import base64
import io


@dataclass
class ExtractedImage:
    """An image extracted from an uploaded test file."""
    image_bytes: bytes
    page_number: int
    position_hint: str  # e.g. "page_1_img_0"
    base64_data: str = ""
    mime_type: str = "image/png"

    def __post_init__(self):
        if not self.base64_data:
            self.base64_data = base64.b64encode(self.image_bytes).decode("utf-8")


@dataclass
class ParsedTest:
    """Result of parsing an uploaded test file."""
    raw_text: str
    text_by_page: list[str] = field(default_factory=list)
    images: list[ExtractedImage] = field(default_factory=list)
    source_format: str = "text"
    metadata: dict = field(default_factory=dict)


IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp")


def parse_upload(uploaded_file, api_key: str = "") -> ParsedTest:
    """Route to the correct parser based on file type."""
    name = uploaded_file.name.lower()
    file_bytes = uploaded_file.read()

    if name.endswith(".zip"):
        return parse_zip(file_bytes, api_key)
    elif name.endswith(".pdf"):
        return parse_pdf(file_bytes)
    elif name.endswith(".docx"):
        return parse_docx(file_bytes)
    elif name.endswith(".txt"):
        return parse_text(file_bytes.decode("utf-8", errors="replace"))
    elif any(name.endswith(ext) for ext in IMAGE_EXTENSIONS):
        return parse_image(file_bytes, name, api_key)
    else:
        return parse_text(file_bytes.decode("utf-8", errors="replace"))


def parse_text(text: str) -> ParsedTest:
    """Wrap plain text into a ParsedTest."""
    return ParsedTest(
        raw_text=text,
        text_by_page=[text],
        source_format="text",
        metadata={"page_count": 1},
    )


def parse_pdf(file_bytes: bytes) -> ParsedTest:
    """Extract text and images from a PDF using PyMuPDF."""
    import fitz

    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text_by_page = []
    images = []

    for page_num, page in enumerate(doc):
        text_by_page.append(page.get_text())

        for img_index, img in enumerate(page.get_images(full=True)):
            xref = img[0]
            try:
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                ext = base_image["ext"]
                mime = f"image/{ext}" if ext != "jpg" else "image/jpeg"

                images.append(ExtractedImage(
                    image_bytes=image_bytes,
                    page_number=page_num,
                    position_hint=f"page_{page_num}_img_{img_index}",
                    mime_type=mime,
                ))
            except Exception:
                continue  # Skip unreadable images

    doc.close()

    return ParsedTest(
        raw_text="\n\n".join(text_by_page),
        text_by_page=text_by_page,
        images=images,
        source_format="pdf",
        metadata={"page_count": len(text_by_page)},
    )


def parse_docx(file_bytes: bytes) -> ParsedTest:
    """Extract text and images from a Word document."""
    from docx import Document

    doc = Document(io.BytesIO(file_bytes))

    # Extract text from paragraphs
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    raw_text = "\n\n".join(paragraphs)

    # Extract images from document relationships
    images = []
    img_index = 0
    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            try:
                image_bytes = rel.target_part.blob
                ext = rel.target_part.content_type.split("/")[-1]
                mime = rel.target_part.content_type

                images.append(ExtractedImage(
                    image_bytes=image_bytes,
                    page_number=0,  # DOCX doesn't have page numbers
                    position_hint=f"docx_img_{img_index}",
                    mime_type=mime,
                ))
                img_index += 1
            except Exception:
                continue

    return ParsedTest(
        raw_text=raw_text,
        text_by_page=[raw_text],
        images=images,
        source_format="docx",
        metadata={"page_count": 1, "paragraph_count": len(paragraphs)},
    )


def parse_image(file_bytes: bytes, filename: str, api_key: str) -> ParsedTest:
    """Extract test content from an image using Claude Vision.

    Sends the image to Claude to read the text and identify any embedded
    diagrams or figures that are part of the test.
    """
    import anthropic

    if not api_key:
        raise ValueError("An API key is required to process image uploads.")

    # Determine MIME type
    ext = filename.rsplit(".", 1)[-1].lower()
    mime_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
        "gif": "image/gif",
        "bmp": "image/bmp",
    }
    mime_type = mime_map.get(ext, "image/png")

    b64 = base64.b64encode(file_bytes).decode("utf-8")

    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": mime_type,
                        "data": b64,
                    },
                },
                {
                    "type": "text",
                    "text": (
                        "This image is a student test or exam. Please extract ALL text "
                        "from the image exactly as written, preserving the structure "
                        "(headings, question numbers, answer choices, instructions, etc.).\n\n"
                        "If there are any diagrams, illustrations, or figures in the image "
                        "that are part of a question, describe them in brackets like "
                        "[IMAGE: description of what the figure shows].\n\n"
                        "Return ONLY the extracted text, nothing else."
                    ),
                },
            ],
        }],
    )

    extracted_text = response.content[0].text

    # Store the original image so it can be placed in the adapted output
    original_image = ExtractedImage(
        image_bytes=file_bytes,
        page_number=0,
        position_hint="uploaded_test_image",
        mime_type=mime_type,
    )

    return ParsedTest(
        raw_text=extracted_text,
        text_by_page=[extracted_text],
        images=[original_image],
        source_format="image",
        metadata={"page_count": 1, "source_filename": filename},
    )


def parse_zip(file_bytes: bytes, api_key: str) -> ParsedTest:
    """Extract and combine content from all supported files inside a ZIP archive."""
    import zipfile

    all_text_parts = []
    all_images = []
    file_count = 0

    with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
        # Sort entries so order is predictable (alphabetical)
        entries = sorted(
            [n for n in zf.namelist() if not n.startswith("__MACOSX") and not n.startswith(".")],
        )

        for entry_name in entries:
            if zf.getinfo(entry_name).is_dir():
                continue

            entry_lower = entry_name.lower()
            entry_bytes = zf.read(entry_name)
            basename = entry_name.rsplit("/", 1)[-1] if "/" in entry_name else entry_name

            try:
                if entry_lower.endswith(".pdf"):
                    result = parse_pdf(entry_bytes)
                elif entry_lower.endswith(".docx"):
                    result = parse_docx(entry_bytes)
                elif entry_lower.endswith(".txt"):
                    result = parse_text(entry_bytes.decode("utf-8", errors="replace"))
                elif any(entry_lower.endswith(ext) for ext in IMAGE_EXTENSIONS):
                    result = parse_image(entry_bytes, basename, api_key)
                else:
                    continue  # Skip unsupported file types

                file_count += 1
                all_text_parts.append(f"--- {basename} ---\n{result.raw_text}")
                all_images.extend(result.images)

            except Exception:
                # Skip files that fail to parse
                continue

    if not all_text_parts:
        raise ValueError("No supported files found in ZIP (PDF, DOCX, TXT, or images).")

    combined_text = "\n\n".join(all_text_parts)

    return ParsedTest(
        raw_text=combined_text,
        text_by_page=all_text_parts,
        images=all_images,
        source_format="zip",
        metadata={"page_count": file_count, "files_processed": file_count},
    )
