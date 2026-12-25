"""FFmpeg encoding, duration verification, and 2x2 QA contact sheet generation."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw

from .audio import find_ffmpeg, find_ffprobe
from .config import VIDEO


def encode_frames_to_mp4(
    frames_dir: Path,
    audio_wav: Path,
    output_mp4: Path,
    fps: int = VIDEO.fps,
    crf: int = VIDEO.crf,
    preset: str = VIDEO.preset,
    audio_bitrate: str = VIDEO.audio_bitrate,
) -> Path:
    """Encode PNG frame sequence + WAV audio into YouTube Shorts / TikTok ready MP4."""
    ffmpeg = find_ffmpeg()
    output_mp4 = Path(output_mp4)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    frame_pattern = str(Path(frames_dir) / "frame_%05d.png")

    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        str(fps),
        "-i",
        frame_pattern,
        "-i",
        str(audio_wav),
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        str(crf),
        "-pix_fmt",
        VIDEO.pixel_format,
        "-c:a",
        "aac",
        "-b:a",
        audio_bitrate,
        "-movflags",
        "+faststart",
        "-shortest",
        str(output_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg video encoding failed: {res.stderr.strip()}")
    return output_mp4


def probe_video_duration(mp4_path: Path) -> float:
    """Return video duration in seconds via ffprobe (or ffmpeg -i fallback)."""
    ffprobe = find_ffprobe()
    if ffprobe:
        cmd = [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp4_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            return float(res.stdout.strip())

    ffmpeg = find_ffmpeg()
    res = subprocess.run([ffmpeg, "-i", str(mp4_path)], capture_output=True, text=True)
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not match:
        raise RuntimeError(f"Could not determine duration of {mp4_path}")
    hours, minutes, seconds = map(float, match.groups())
    return hours * 3600.0 + minutes * 60.0 + seconds


def build_contact_sheet(
    frame_paths: List[Path],
    output_png: Path,
    labels: Optional[List[str]] = None,
    thumb_size: Tuple[int, int] = (360, 640),
    padding: int = 16,
) -> Path:
    """Combine 4 keyframe PNGs (one per beat) into a 2x2 QA contact sheet."""
    if len(frame_paths) < 4:
        raise ValueError("Contact sheet expects at least 4 frames.")
    selected = frame_paths[:4]
    tw, th = thumb_size
    sheet_w = tw * 2 + padding * 3
    sheet_h = th * 2 + padding * 3
    sheet = Image.new("RGB", (sheet_w, sheet_h), (28, 24, 26))
    draw = ImageDraw.Draw(sheet)

    positions = [
        (padding, padding),
        (padding * 2 + tw, padding),
        (padding, padding * 2 + th),
        (padding * 2 + tw, padding * 2 + th),
    ]
    for idx, (fp, (px, py)) in enumerate(zip(selected, positions)):
        img = Image.open(fp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(img, (px, py))
        if labels and idx < len(labels):
            badge_w = min(tw - 20, max(120, len(labels[idx]) * 10 + 24))
            draw.rounded_rectangle(
                [px + 10, py + 10, px + 10 + badge_w, py + 38],
                radius=10,
                fill=(24, 20, 22),
            )
            draw.text((px + 20, py + 18), labels[idx], fill=(255, 250, 238))

    output_png = Path(output_png)
    output_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output_png, format="PNG")
    return output_png
