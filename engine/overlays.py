"""Text sanitization, RTL Arabic shaping, and wrapping helpers."""

from __future__ import annotations

import re
from typing import List

# Avoid single-ligature ﷺ glyph (U+FDFA) which renders as tofu in many fonts.
LIGATURE_REPLACEMENTS = {
    "\ufdfa": "صلى الله عليه وسلم",
    "\ufdfb": "جل جلاله",
}


def sanitize_text(text: str, lang: str = "en") -> str:
    """Replace unsupported ligature glyphs cleanly."""
    cleaned = text
    for bad, good in LIGATURE_REPLACEMENTS.items():
        if bad in cleaned:
            replacement = good if lang == "ar" else "peace be upon him"
            cleaned = cleaned.replace(bad, replacement)
    # GeezaPro lacks the em-dash and ASCII hyphen glyphs; replace with Arabic comma
    if lang == "ar":
        cleaned = cleaned.replace(" — ", "، ").replace(" – ", "، ").replace(" - ", "، ")
        cleaned = cleaned.replace("—", "،").replace("–", "،")
    return re.sub(r"\s+", " ", cleaned).strip()


def contains_arabic(text: str) -> bool:
    """Return True if string includes Arabic Unicode characters."""
    return any("\u0600" <= ch <= "\u06FF" or "\u0750" <= ch <= "\u077F" for ch in text)


def shape_for_pillow(text: str) -> str:
    """Reshape connected Arabic glyphs and apply BiDi visual order for Pillow.

    Only needed when rendering without PangoCairo / Raqm.
    """
    if not contains_arabic(text):
        return text
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display

        configuration = {
            "delete_harakat": False,
            "support_ligatures": True,
        }
        reshaper = arabic_reshaper.ArabicReshaper(configuration=configuration)
        reshaped = reshaper.reshape(text)
        return get_display(reshaped)
    except Exception:
        return text


def wrap_lines(text: str, max_chars: int = 34) -> List[str]:
    """Word-wrap text cleanly into balanced lines."""
    words = text.split()
    if not words:
        return []
    lines: List[str] = []
    current = words[0]
    for w in words[1:]:
        if len(current) + 1 + len(w) <= max_chars:
            current = f"{current} {w}"
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines
