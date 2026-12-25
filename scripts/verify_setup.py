#!/usr/bin/env python3
"""Verify Python packages, rendering backends, ffmpeg/ffprobe, and fonts."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.audio import find_ffmpeg, find_ffprobe  # noqa: E402
from engine.config import FONT_CANDIDATES  # noqa: E402
from engine.pipeline import choose_backend  # noqa: E402


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"Active render backend (auto): {choose_backend('auto')}")
    try:
        print(f"ffmpeg: {find_ffmpeg()}")
    except Exception as e:
        print(f"ffmpeg: MISSING ({e})")
    print(f"ffprobe: {find_ffprobe() or 'not found (will fallback to ffmpeg -i)'}")
    print(f"macOS say: {shutil.which('say') or 'not available'}")

    for kind, paths in FONT_CANDIDATES.items():
        found = [p for p in paths if Path(p).exists()]
        print(f"font[{kind}]: {found[0] if found else 'MISSING'}")

    for mod in ("numpy", "PIL", "arabic_reshaper", "bidi", "edge_tts", "cairo", "gi", "google.genai"):
        try:
            __import__(mod)
            print(f"pkg[{mod}]: OK")
        except Exception:
            print(f"pkg[{mod}]: missing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
