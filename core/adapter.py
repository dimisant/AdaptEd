"""
Claude API integration for adapting tests.
"""

import json
import re
import anthropic
from config.prompts import SYSTEM_PROMPT, build_adaptation_prompt


def adapt_test(
    test_text: str,
    conditions: list[str],
    intensity: str,
    api_key: str,
    image_descriptions: list[dict] | None = None,
) -> dict:
    """Send a test to Claude and get back the adapted version as a dict.

    Returns the parsed JSON response from Claude with the adapted test structure.
    Raises ValueError if Claude returns invalid JSON after retries.
    """
    client = anthropic.Anthropic(api_key=api_key)

    user_prompt = build_adaptation_prompt(
        test_text=test_text,
        conditions=conditions,
        intensity=intensity,
        image_descriptions=image_descriptions,
    )

    adapted = _call_claude(client, user_prompt)
    return adapted


def _fix_json(text: str) -> str:
    """Attempt to fix common JSON issues from LLM output."""
    # Remove trailing commas before } or ]
    text = re.sub(r',\s*([}\]])', r'\1', text)
    # Fix single-quoted strings to double-quoted
    # (only simple cases — avoid breaking strings that contain quotes)
    text = re.sub(r"(?<=[\[{,:])\s*'([^']*?)'\s*(?=[,\]}:])", r' "\1"', text)
    # Remove any trailing text after the last } or ]
    # Find the last closing brace/bracket
    last_close = max(text.rfind('}'), text.rfind(']'))
    if last_close > 0:
        text = text[:last_close + 1]
    return text


def _call_claude(client: anthropic.Anthropic, user_prompt: str, retries: int = 2) -> dict:
    """Call Claude and parse the JSON response, with retry on parse failure."""
    last_error = None
    raw_text = ""

    for attempt in range(retries + 1):
        prompt = user_prompt
        if attempt > 0 and raw_text:
            prompt = (
                f"Your previous response was not valid JSON. Here was the error:\n"
                f"{last_error}\n\n"
                f"Please try again. Return ONLY valid JSON, no markdown fences. "
                f"Make sure all property names and string values use double quotes. "
                f"Keep the response concise to avoid truncation.\n\n"
                f"{user_prompt}"
            )

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8192,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        raw_text = response.content[0].text.strip()

        # Strip markdown code fences if present
        if raw_text.startswith("```"):
            lines = raw_text.split("\n")
            lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            raw_text = "\n".join(lines)

        # Try parsing as-is first
        try:
            return json.loads(raw_text)
        except json.JSONDecodeError:
            pass

        # Try fixing common issues
        try:
            fixed = _fix_json(raw_text)
            return json.loads(fixed)
        except json.JSONDecodeError as e:
            last_error = str(e)
            continue

    raise ValueError(
        f"Claude returned invalid JSON after {retries + 1} attempts. "
        f"Last error: {last_error}"
    )
