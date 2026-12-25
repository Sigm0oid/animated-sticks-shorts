#!/usr/bin/env python3
"""Render one bilingual (or single-language) episode from a JSON spec."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.pipeline import render_episode  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Render stick-figure Shorts from an episode JSON spec.")
    parser.add_argument("spec", type=Path, help="Path to episode JSON spec.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output episode directory.")
    parser.add_argument("--langs", nargs="+", choices=["en", "ar"], default=None, help="Languages to render.")
    parser.add_argument("--backend", choices=["auto", "cairo", "pillow"], default="auto", help="Rendering backend.")
    parser.add_argument("--skip-tts", action="store_true", help="Reuse existing voice_*.wav files.")
    parser.add_argument("--no-say-fallback", action="store_true", help="Disable macOS `say` TTS fallback.")
    args = parser.parse_args()

    metadata = render_episode(
        spec_path=args.spec,
        out_dir=args.out_dir,
        langs=args.langs,
        backend=args.backend,
        skip_tts=args.skip_tts,
        allow_say_fallback=not args.no_say_fallback,
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
