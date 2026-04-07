"""
Image contextualization using Claude Vision.

Sends extracted images to Claude to understand what they show and which
questions they belong to, so the adapter can map them correctly.
"""

import json
import anthropic
from config.prompts import IMAGE_CONTEXT_PROMPT
from core.parser import ExtractedImage


def contextualize_images(
    images: list[ExtractedImage],
    test_text: str,
    api_key: str,
    batch_size: int = 5,
) -> list[dict]:
    """Send images to Claude Vision to understand their role in the test.

    Returns a list of dicts with keys: id, description, question_number, is_essential.
    """
    if not images:
        return []

    client = anthropic.Anthropic(api_key=api_key)
    all_contexts = []

    # Process images in batches
    for batch_start in range(0, len(images), batch_size):
        batch = images[batch_start : batch_start + batch_size]
        batch_contexts = _contextualize_batch(client, batch, test_text, batch_start)
        all_contexts.extend(batch_contexts)

    return all_contexts


def _contextualize_batch(
    client: anthropic.Anthropic,
    images: list[ExtractedImage],
    test_text: str,
    start_id: int,
) -> list[dict]:
    """Send a batch of images to Claude Vision for contextualization."""
    content = []

    # Add each image
    for i, img in enumerate(images):
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": img.mime_type,
                "data": img.base64_data,
            },
        })
        content.append({
            "type": "text",
            "text": f"Image {start_id + i} (from {img.position_hint})",
        })

    # Add the prompt with text context
    # Truncate test text to avoid exceeding token limits
    truncated_text = test_text[:3000] if len(test_text) > 3000 else test_text
    prompt_text = IMAGE_CONTEXT_PROMPT.format(text_context=truncated_text)
    content.append({"type": "text", "text": prompt_text})

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": content}],
        )

        raw = response.content[0].text.strip()
        if raw.startswith("```"):
            lines = raw.split("\n")[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            raw = "\n".join(lines)

        result = json.loads(raw)
        return result.get("images", [])

    except (json.JSONDecodeError, anthropic.APIError):
        # If vision fails, return basic descriptions
        return [
            {
                "id": start_id + i,
                "description": f"Image from {img.position_hint}",
                "question_number": None,
                "is_essential": True,
            }
            for i, img in enumerate(images)
        ]
