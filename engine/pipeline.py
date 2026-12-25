"""End-to-end reusable episode rendering pipeline."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from .audio import extract_rms_envelope, generate_voiceover
from .config import DEFAULT_BEATS, VIDEO
from .overlays import sanitize_text
from .video import build_contact_sheet, encode_frames_to_mp4, probe_video_duration


def choose_backend(preferred: str = "auto") -> str:
    """Select rendering backend: PyCairo+PangoCairo when available, else Pillow 2x."""
    if preferred == "pillow":
        return "pillow"
    if preferred in ("auto", "cairo"):
        try:
            import cairo  # noqa: F401
            import gi

            gi.require_version("Pango", "1.0")
            gi.require_version("PangoCairo", "1.0")
            from gi.repository import Pango, PangoCairo  # noqa: F401

            return "cairo"
        except Exception:
            if preferred == "cairo":
                raise RuntimeError(
                    "Cairo/PangoCairo backend requested but PyCairo/PyGObject/Pango are not installed."
                )
            return "pillow"
    raise ValueError(f"Unknown backend: {preferred}")


def get_renderer(backend: str):
    if backend == "cairo":
        from .renderer_cairo import render_frame_cairo

        return render_frame_cairo
    from .renderer_pillow import render_frame_pillow

    return render_frame_pillow


def _select_beat(progress: float, beats: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Return active beat metadata for normalized progress in [0, 1]."""
    if beats:
        for b in beats:
            if b["start"] <= progress <= b["end"]:
                span = max(1e-6, b["end"] - b["start"])
                local_t = max(0.0, min(1.0, (progress - b["start"]) / span))
                return {**b, "local_t": local_t}
        last = beats[-1]
        return {**last, "local_t": 1.0}

    for name, start, end in DEFAULT_BEATS:
        if start <= progress <= end:
            local_t = max(0.0, min(1.0, (progress - start) / (end - start)))
            return {"name": name, "start": start, "end": end, "local_t": local_t}
    return {"name": "takeaway", "start": 0.76, "end": 1.0, "local_t": 1.0}


def _select_caption(
    current_time: float,
    total_duration: float,
    captions: List[Dict[str, Any]],
) -> str:
    if not captions:
        return ""
    progress = current_time / max(1e-6, total_duration)
    for item in captions:
        if item["start"] <= progress <= item["end"]:
            return str(item["text"])
    return str(captions[-1]["text"])


def render_language_track(
    spec: Dict[str, Any],
    lang: str,
    out_dir: Path,
    *,
    backend: str = "auto",
    skip_tts: bool = False,
    allow_say_fallback: bool = True,
) -> Dict[str, Any]:
    """Render one language version (audio + lip-sync + frames + MP4 + QA sheet)."""
    chosen_backend = choose_backend(backend)
    render_frame = get_renderer(chosen_backend)

    lang_cfg = spec[lang]
    script_text = sanitize_text(lang_cfg["script"], lang=lang)
    out_dir.mkdir(parents=True, exist_ok=True)

    script_path = out_dir / f"script_{lang}.txt"
    script_path.write_text(script_text + "\n", encoding="utf-8")

    wav_path = out_dir / f"voice_{lang}.wav"
    if skip_tts and wav_path.exists():
        tts_engine = "existing-wav"
    else:
        wav_path, tts_engine = generate_voiceover(
            script_text,
            lang=lang,
            output_wav=wav_path,
            voice=lang_cfg.get("voice"),
            rate=lang_cfg.get("rate"),
            tail_hold_sec=float(spec.get("tail_hold_sec", 0.55)),
            allow_say_fallback=allow_say_fallback,
        )

    rms, mouths, duration = extract_rms_envelope(wav_path, fps=VIDEO.fps)
    total_frames = len(mouths)

    badges = {
        "hook": sanitize_text(lang_cfg.get("hook_badge", ""), lang=lang),
        "reveal": sanitize_text(lang_cfg.get("reveal_badge", ""), lang=lang),
        "source": sanitize_text(lang_cfg.get("source_badge", ""), lang=lang),
        "takeaway": sanitize_text(lang_cfg.get("takeaway_badge", ""), lang=lang),
    }

    captions_raw = lang_cfg.get("captions", [])
    captions = [
        {
            "start": float(c["start"]),
            "end": float(c["end"]),
            "text": sanitize_text(str(c["text"]), lang=lang),
        }
        for c in captions_raw
    ]

    beats = spec.get("beats")
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"sticks_{lang}_"))
    try:
        frame_paths: List[Path] = []
        for idx in range(total_frames):
            t_sec = idx / float(VIDEO.fps)
            progress = t_sec / max(1e-6, duration)
            beat = _select_beat(progress, beats)
            beat_name = beat["name"]
            badge_text = badges.get(beat_name, "")
            caption_text = _select_caption(t_sec, duration, captions)

            frame_path = tmp_dir / f"frame_{idx:05d}.png"
            render_frame(
                output_path=frame_path,
                lang=lang,
                frame_idx=idx,
                total_frames=total_frames,
                t_sec=t_sec,
                progress=progress,
                beat_name=beat_name,
                beat_local_t=float(beat["local_t"]),
                mouth_shape=mouths[idx],
                rms=rms[idx],
                badge_text=badge_text,
                caption_text=caption_text,
                show_heart=(beat_name == "takeaway"),
            )
            frame_paths.append(frame_path)

        mp4_path = out_dir / f"video_{lang}.mp4"
        encode_frames_to_mp4(tmp_dir, wav_path, mp4_path, fps=VIDEO.fps)
        final_duration = probe_video_duration(mp4_path)

        # Build 2x2 QA contact sheet picking midpoints of the 4 beats
        sample_progresses = [0.12, 0.38, 0.64, 0.88]
        sample_frames = [
            frame_paths[min(total_frames - 1, int(round(p * (total_frames - 1))))]
            for p in sample_progresses
        ]
        qa_path = out_dir / f"qa_contact_sheet_{lang}.png"
        build_contact_sheet(
            sample_frames,
            qa_path,
            labels=[
                f"1. Hook ({sample_progresses[0]*final_duration:.1f}s)",
                f"2. Reveal ({sample_progresses[1]*final_duration:.1f}s)",
                f"3. Source ({sample_progresses[2]*final_duration:.1f}s)",
                f"4. Takeaway ({sample_progresses[3]*final_duration:.1f}s)",
            ],
        )

        in_range = VIDEO.min_duration <= final_duration <= VIDEO.max_duration
        return {
            "lang": lang,
            "backend": chosen_backend,
            "tts_engine": tts_engine,
            "duration_sec": round(final_duration, 2),
            "duration_ok_10_15s": in_range,
            "frames": total_frames,
            "video": str(mp4_path),
            "audio": str(wav_path),
            "script": str(script_path),
            "qa_contact_sheet": str(qa_path),
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def render_episode(
    spec_path: Path,
    out_dir: Path,
    *,
    langs: Optional[List[str]] = None,
    backend: str = "auto",
    skip_tts: bool = False,
    allow_say_fallback: bool = True,
) -> Dict[str, Any]:
    """Render all requested languages for an episode JSON spec and save metadata."""
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target_langs = langs or [k for k in ("en", "ar") if k in spec]

    results: Dict[str, Any] = {}
    for lang in target_langs:
        results[lang] = render_language_track(
            spec,
            lang=lang,
            out_dir=out_dir,
            backend=backend,
            skip_tts=skip_tts,
            allow_say_fallback=allow_say_fallback,
        )

    metadata = {
        **spec.get("metadata", {}),
        "slug": spec.get("slug", ""),
        "date": spec.get("date", ""),
        "source_citation": spec.get("source_citation", ""),
        "verification_notes": spec.get("verification_notes", ""),
        "render_report": results,
    }
    metadata_path = out_dir / "metadata.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metadata
