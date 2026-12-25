#!/usr/bin/env python3
"""Generate a new verified bilingual episode JSON spec using the Gemini API.

Reads `episodes_log.json` to avoid repeating any previous topic/Sahabi,
prompts Gemini with the configured use-case prompt (default: Sahaba Daily Bilingual),
validates the output schema, and writes `episode_spec.json`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.overlays import sanitize_text  # noqa: E402


def _extract_json(raw: str) -> Dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def _load_log(log_path: Path) -> List[Dict[str, Any]]:
    if not log_path.exists():
        return []
    data = json.loads(log_path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    return data.get("episodes", [])


def build_prompt(use_case_prompt: str, log_entries: List[Dict[str, Any]], today: str) -> str:
    used = [
        f"- {e.get('date', '')}: {e.get('slug', '')} ({e.get('subject', e.get('sahabi', ''))})"
        for e in log_entries
    ]
    used_block = "\n".join(used) if used else "(none yet)"

    return f"""{use_case_prompt}

---
ALREADY COVERED (DO NOT REPEAT):
{used_block}

TODAY'S DATE: {today}

Return ONLY valid JSON (no markdown fences) matching this exact schema:
{{
  "date": "{today}",
  "slug": "short-kebab-case-slug",
  "subject": "Exact name of the Sahabi",
  "tail_hold_sec": 0.55,
  "source_citation": "Exact collection, book/hadith number, and authenticity grading",
  "verification_notes": "Brief verification note confirming authentic source",
  "en": {{
    "script": "Crisp 10-14 second natural English voiceover (~25-33 words). Avoid the ﷺ ligature; write 'peace be upon him' if mentioning the Prophet.",
    "hook_badge": "Short hook pill (<= 6 words)",
    "reveal_badge": "Sahabi name badge (<= 7 words)",
    "source_badge": "Source citation badge (<= 6 words)",
    "takeaway_badge": "Memorable takeaway quote (<= 7 words)",
    "captions": [
      {{"start": 0.0, "end": 0.24, "text": "Short hook caption"}},
      {{"start": 0.24, "end": 0.52, "text": "Short reveal caption"}},
      {{"start": 0.52, "end": 0.76, "text": "Short source caption"}},
      {{"start": 0.76, "end": 1.0, "text": "Short takeaway caption"}}
    ]
  }},
  "ar": {{
    "script": "نص عربي فصيح واضح ومشوّق مدته 10-14 ثانية (حوالي 22-30 كلمة) مع تشكيل خفيف للنطق الصحيح. اكتب صلى الله عليه وسلم كاملة بدون رمز ﷺ.",
    "hook_badge": "شارة البداية القصيرة",
    "reveal_badge": "اسم الصحابي رضي الله عنه",
    "source_badge": "المصدر الصحيح ورقمه",
    "takeaway_badge": "العبرة القصيرة",
    "captions": [
      {{"start": 0.0, "end": 0.24, "text": "تعليق البداية"}},
      {{"start": 0.24, "end": 0.52, "text": "تعليق الكشف"}},
      {{"start": 0.52, "end": 0.76, "text": "تعليق المصدر"}},
      {{"start": 0.76, "end": 1.0, "text": "تعليق العبرة"}}
    ]
  }},
  "metadata": {{
    "episode_title_en": "Short hook-driven title #Shorts",
    "episode_title_ar": "عنوان مشوق قصير #Shorts",
    "description_en": "1-2 sentences + exact source citation + 4-5 hashtags (#Shorts #Sahaba #IslamicHistory #Seerah #Hadith).",
    "description_ar": "جملة أو جملتان + المصدر الصحيح + 4-5 وسوم."
  }}
}}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate an episode JSON spec using Gemini.")
    parser.add_argument(
        "--prompt-file",
        type=Path,
        default=ROOT / "use-cases" / "sahaba-daily-bilingual" / "PROMPT.md",
    )
    parser.add_argument("--log", type=Path, default=ROOT / "episodes_log.json")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--date", default=dt.date.today().isoformat())
    parser.add_argument("--model", default=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"))
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is required.")

    from google import genai

    use_case_prompt = args.prompt_file.read_text(encoding="utf-8")
    log_entries = _load_log(args.log)
    full_prompt = build_prompt(use_case_prompt, log_entries, args.date)

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=args.model,
        contents=full_prompt,
        config={"response_mime_type": "application/json"},
    )
    spec = _extract_json(response.text)

    # Sanitize ligatures defensively
    for lang in ("en", "ar"):
        if lang in spec:
            for field in ("script", "hook_badge", "reveal_badge", "source_badge", "takeaway_badge"):
                if field in spec[lang]:
                    spec[lang][field] = sanitize_text(str(spec[lang][field]), lang=lang)
            for cap in spec[lang].get("captions", []):
                cap["text"] = sanitize_text(str(cap["text"]), lang=lang)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated episode spec: {args.out} (slug={spec.get('slug')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
