#!/usr/bin/env python3
"""Generate a 2x2 character/pose/lip-sync reference sheet PNG for docs & QA."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.renderer_pillow import render_frame_pillow  # noqa: E402
from engine.video import build_contact_sheet  # noqa: E402


def main() -> int:
    out_png = ROOT / "assets" / "character_sheet.png"
    configs = [
        ("hook", 0.5, "closed", "Wait — do you know him?", "A curious hook pose", False),
        ("reveal", 0.5, "wide", "Bilal ibn Rabah (may Allah be pleased with him)", "Punch-zoom + open arms", False),
        ("source", 0.5, "medium", "Sahih al-Bukhari #1149", "Calm storytelling gesture", False),
        ("takeaway", 0.8, "small", "Steadfastness opens doors.", "Hand over heart + sparkles", True),
    ]
    tmp_files = []
    with tempfile.TemporaryDirectory() as td:
        for i, (beat, lt, mouth, badge, cap, heart) in enumerate(configs):
            fp = Path(td) / f"pose_{i}.png"
            render_frame_pillow(
                output_path=fp,
                lang="en",
                frame_idx=i * 30,
                total_frames=288,
                t_sec=i * 1.2 + 0.5,
                progress=i * 0.25 + 0.12,
                beat_name=beat,
                beat_local_t=lt,
                mouth_shape=mouth,
                rms=0.5,
                badge_text=badge,
                caption_text=cap,
                show_heart=heart,
                supersample=2,
            )
            tmp_files.append(fp)

        build_contact_sheet(
            tmp_files,
            out_png,
            labels=[
                "1. Hook (closed smile)",
                "2. Reveal (wide mouth)",
                "3. Source (medium mouth)",
                "4. Takeaway (small mouth)",
            ],
        )
    print(f"Saved character sheet to {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
