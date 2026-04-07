"""
Data structures defining evidence-based accommodations for each condition.

To add a new condition, add a new key to the ACCOMMODATIONS dict with the same
structure. No other code changes are needed.
"""

ACCOMMODATIONS = {
    "adhd": {
        "display_name": "ADHD",
        "description": "Attention-Deficit/Hyperactivity Disorder",
        "formatting": {
            "max_sentences_per_chunk": 3,
            "one_question_per_section": True,
            "bold_key_instructions": True,
            "explicit_numbering": True,
            "break_suggestions": True,
            "break_every_n_questions": 6,
            "reduce_visual_clutter": True,
            "read_aloud_markers": True,
        },
        "intensity_overrides": {
            "light": {
                "break_suggestions": False,
                "one_question_per_section": False,
                "read_aloud_markers": False,
            },
            "maximum": {
                "max_sentences_per_chunk": 2,
                "break_every_n_questions": 4,
            },
        },
    },
    "dyslexia": {
        "display_name": "Dyslexia",
        "description": "Reading and decoding difficulty",
        "formatting": {
            "font_family": "Arial",
            "min_font_size_pt": 14,
            "line_height_multiplier": 1.5,
            "letter_spacing_px": 1,
            "max_words_per_sentence": 15,
            "use_bullet_points": True,
            "avoid_italics": True,
            "left_align": True,
            "background_color": "#FFF8F0",
        },
        "intensity_overrides": {
            "light": {
                "min_font_size_pt": 12,
                "letter_spacing_px": 0,
            },
            "maximum": {
                "min_font_size_pt": 18,
                "letter_spacing_px": 2,
                "line_height_multiplier": 2.0,
            },
        },
    },
}


def get_rules_for_conditions(conditions: list[str], intensity: str = "standard") -> dict:
    """Merge accommodation rules for selected conditions and intensity level.

    Returns a flat dict of all formatting rules, with intensity overrides applied.
    """
    merged = {}
    for condition in conditions:
        if condition not in ACCOMMODATIONS:
            continue
        rules = dict(ACCOMMODATIONS[condition]["formatting"])
        overrides = ACCOMMODATIONS[condition]["intensity_overrides"].get(intensity, {})
        rules.update(overrides)
        merged.update(rules)
    return merged
