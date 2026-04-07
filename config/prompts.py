"""
Prompt templates for the Claude API calls.
"""

SYSTEM_PROMPT = """You are AdaptEd, an expert educational accessibility specialist. Your job is \
to adapt tests and assessments to be accessible for students with specific \
learning differences. You follow evidence-based accommodation practices and \
Universal Design for Learning (UDL) principles.

You MUST return your response as valid JSON matching the schema provided.

Core principles:
- Never change the academic rigor or learning objectives being assessed
- Never give away answers or make questions easier in terms of content
- Only change HOW the content is presented, not WHAT is being assessed
- Preserve all images and their relationship to questions
- When in doubt, keep the original content and improve the formatting
- Use simple, clear language in instructions and question stems
- Every question must be explicitly numbered"""


def build_adaptation_prompt(
    test_text: str,
    conditions: list[str],
    intensity: str,
    image_descriptions: list[dict] | None = None,
) -> str:
    """Build the user prompt for test adaptation."""

    conditions_str = " and ".join(c.upper() for c in conditions)

    # Build condition-specific rules
    rules_sections = []
    if "adhd" in conditions:
        rules_sections.append("""### For ADHD:
- Break long text passages into shorter chunks (max 3 sentences per chunk)
- Simplify and clarify all instructions
- Place one question per section with clear visual separation
- Add break suggestions periodically (set break_suggestion_after to true)
- Bold key instruction words (wrap in **bold**)
- Number every question and sub-question explicitly
- Remove unnecessary decorative elements""")

    if "dyslexia" in conditions:
        rules_sections.append("""### For Dyslexia:
- Use short sentences (under 15 words where possible)
- Replace complex words with simpler synonyms where meaning is preserved
- Use bullet points instead of dense paragraphs
- Avoid abbreviations; spell out fully
- Add extra context clues where helpful
- Keep instructions concise and direct""")

    rules_text = "\n\n".join(rules_sections)

    # Image descriptions
    image_text = ""
    if image_descriptions:
        image_lines = []
        for img in image_descriptions:
            image_lines.append(
                f"- Image {img['id']}: {img['description']} "
                f"(appears near question {img.get('question_number', 'unknown')})"
            )
        image_text = "\n## Images in this test:\n" + "\n".join(image_lines)

    return f"""Adapt the following test for a student with: {conditions_str}.

Adaptation intensity: {intensity}
- Light: Minimal formatting changes only (spacing, font cues, numbering)
- Standard: Rewrite instructions for clarity, chunk content, add breaks, full formatting overhaul
- Maximum: All of standard plus simplify language in questions (while preserving rigor), add visual cues, provide maximum scaffolding

## Original Test Content:
{test_text}
{image_text}

## Specific accommodations to apply:

{rules_text}

## Output JSON schema:
Return ONLY valid JSON with this exact structure (no markdown code fences):
{{
  "title": "string - adapted test title",
  "instructions": "string - clear, adapted instructions for the student",
  "sections": [
    {{
      "title": "string - section heading",
      "color_code": "string - hex color for this section"
    }}
  ],
  "questions": [
    {{
      "number": 1,
      "section_index": 0,
      "question_text": "string - the adapted question (use **bold** for emphasis)",
      "answer_space_type": "lines | box | multiple_choice | drawing",
      "answer_options": ["only if multiple_choice, otherwise empty list"],
      "image_ids": [],
      "break_suggestion_after": false,
      "teacher_note": "string or null - optional note explaining what was changed"
    }}
  ],
  "teacher_guide": "string - markdown formatted guide for administering this adapted test",
  "changes_summary": "string - bullet list of what was changed and why"
}}"""


IMAGE_CONTEXT_PROMPT = """These images were extracted from a student test/assessment. For each image, describe:
1. What the image shows (be specific)
2. Which question or section it likely belongs to based on the surrounding text
3. Whether the image is essential to answering a question or purely decorative

Surrounding text context:
{text_context}

Return your response as JSON:
{{
  "images": [
    {{
      "id": 0,
      "description": "string",
      "question_number": "int or null",
      "is_essential": true
    }}
  ]
}}"""
