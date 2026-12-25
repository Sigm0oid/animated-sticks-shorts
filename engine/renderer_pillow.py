"""2x supersampled Flash-style vector renderer using Pillow + arabic-reshaper/bidi."""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

from .character import _draw_sparkle, draw_host_pillow
from .config import FONT_CANDIDATES, FRAMING, PALETTE, VIDEO
from .overlays import contains_arabic, shape_for_pillow, wrap_lines
from .room import draw_room_pillow


@lru_cache(maxsize=32)
def _load_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = FONT_CANDIDATES.get(kind, FONT_CANDIDATES["latin_bold"])
    for path in candidates:
        p = Path(path)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _prepare_text(text: str, lang: str) -> str:
    if lang == "ar" or contains_arabic(text):
        return shape_for_pillow(text)
    return text


def _draw_pill_text(
    draw: ImageDraw.ImageDraw,
    *,
    text: str,
    lang: str,
    center_y: float,
    max_width: float,
    canvas_w: int,
    scale: float,
    bg_color: Tuple[int, int, int],
    text_color: Tuple[int, int, int],
    border_color: Tuple[int, int, int],
    font_size: int = 30,
    accent_dot: bool = False,
    accent_color: Tuple[int, int, int] = PALETTE.pill_accent,
) -> None:
    if not text.strip():
        return

    is_ar = lang == "ar" or contains_arabic(text)
    font_kind = "arabic_bold" if is_ar else "latin_bold"
    max_chars = 26 if is_ar else 30
    lines_raw = wrap_lines(text, max_chars=max_chars)
    if len(lines_raw) > 2:
        lines_raw = wrap_lines(text, max_chars=36)[:2]

    font = _load_font(font_kind, int(round(font_size * scale)))
    rendered_lines = [_prepare_text(line, lang) for line in lines_raw]

    line_sizes = []
    for line in rendered_lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_sizes.append((bbox[2] - bbox[0], bbox[3] - bbox[1]))

    text_w = max(w for w, _ in line_sizes)
    line_gap = int(round(10 * scale))
    total_text_h = sum(h for _, h in line_sizes) + line_gap * (len(line_sizes) - 1)

    pad_x = 30 * scale
    pad_y = 18 * scale
    extra_accent = (22 * scale) if accent_dot else 0.0
    pill_w = min(max_width * scale, text_w + pad_x * 2 + extra_accent)
    pill_h = total_text_h + pad_y * 2

    # Shrink font slightly if still wider than max_width
    if text_w + pad_x * 2 + extra_accent > max_width * scale and font_size > 20:
        _draw_pill_text(
            draw,
            text=text,
            lang=lang,
            center_y=center_y,
            max_width=max_width,
            canvas_w=canvas_w,
            scale=scale,
            bg_color=bg_color,
            text_color=text_color,
            border_color=border_color,
            font_size=font_size - 4,
            accent_dot=accent_dot,
            accent_color=accent_color,
        )
        return

    cx = (canvas_w * scale) / 2.0
    cy = center_y * scale
    x0 = cx - pill_w / 2.0
    y0 = cy - pill_h / 2.0
    x1 = cx + pill_w / 2.0
    y1 = cy + pill_h / 2.0

    # Soft drop shadow
    draw.rounded_rectangle(
        [x0 + 4 * scale, y0 + 6 * scale, x1 + 4 * scale, y1 + 6 * scale],
        radius=pill_h * 0.42,
        fill=(32, 24, 24),
    )
    draw.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=pill_h * 0.42,
        fill=bg_color,
        outline=border_color,
        width=max(2, int(round(5 * scale))),
    )

    if accent_dot:
        dot_r = 7 * scale
        dx = (x1 - 22 * scale) if is_ar else (x0 + 22 * scale)
        draw.ellipse([dx - dot_r, cy - dot_r, dx + dot_r, cy + dot_r], fill=accent_color)

    curr_y = y0 + pad_y
    shift_x = (-8 * scale if is_ar else 8 * scale) if accent_dot else 0.0
    for line, (lw, lh) in zip(rendered_lines, line_sizes):
        bbox = draw.textbbox((0, 0), line, font=font)
        tx = cx + shift_x - lw / 2.0 - bbox[0]
        ty = curr_y - bbox[1]
        draw.text((tx, ty), line, font=font, fill=text_color)
        curr_y += lh + line_gap


def _draw_question_bubble(
    draw: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    t_sec: float,
    scale: float,
) -> None:
    """Draw a floating curious `?` speech/thought bubble during the Hook beat."""
    bx = hx + 150 * scale
    by = hy - 145 * scale + math.sin(t_sec * 5.0) * 8 * scale
    r = 46 * scale
    lw = max(3, int(round(6 * scale)))

    # Trailing thought dots
    for dx, dy, dr in ((-56, 56, 10), (-82, 82, 7)):
        draw.ellipse(
            [bx + dx * scale - dr * scale, by + dy * scale - dr * scale, bx + dx * scale + dr * scale, by + dy * scale + dr * scale],
            fill=PALETTE.bubble_bg,
            outline=PALETTE.outline,
            width=max(2, int(round(4 * scale))),
        )
    draw.ellipse([bx - r, by - r, bx + r, by + r], fill=PALETTE.bubble_bg, outline=PALETTE.outline, width=lw)
    font = _load_font("latin_bold", int(round(56 * scale)))
    bbox = draw.textbbox((0, 0), "?", font=font)
    qw = bbox[2] - bbox[0]
    qh = bbox[3] - bbox[1]
    draw.text((bx - qw / 2 - bbox[0], by - qh / 2 - bbox[1]), "?", font=font, fill=PALETTE.pill_accent)


def _draw_beat_sparkles(
    draw: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    beat_name: str,
    t_sec: float,
    scale: float,
) -> None:
    if beat_name not in ("reveal", "takeaway"):
        return
    pulse = 0.85 + 0.20 * math.sin(t_sec * 7.5)
    offsets = (
        [(-165, -110, 24), (165, -105, 22), (-145, 35, 15), (175, 20, 17)]
        if beat_name == "reveal"
        else [(-155, -105, 20), (160, -90, 24), (130, 85, 16)]
    )
    for ox, oy, rad in offsets:
        _draw_sparkle(
            draw,
            hx + ox * scale,
            hy + oy * scale + math.sin(t_sec * 4.0 + ox) * 5 * scale,
            rad * scale * pulse,
            PALETTE.sparkle,
            PALETTE.outline,
            scale,
        )


def render_frame_pillow(
    *,
    output_path: Path,
    lang: str,
    frame_idx: int,
    total_frames: int,
    t_sec: float,
    progress: float,
    beat_name: str,
    beat_local_t: float,
    mouth_shape: str,
    rms: float,
    badge_text: str,
    caption_text: str,
    show_heart: bool = False,
    supersample: int = 2,
) -> Path:
    """Render one 720x1280 frame with 2x supersampling for crisp Flash vectors."""
    w, h = VIDEO.width, VIDEO.height
    s = float(supersample)
    img = Image.new("RGB", (int(w * s), int(h * s)), PALETTE.wall_base)
    draw = ImageDraw.Draw(img)

    # Background room
    draw_room_pillow(draw, w, h, scale=s)

    # Punch-zoom on Reveal beat, gentle breathing settle elsewhere
    if beat_name == "reveal":
        ease = math.sin(min(1.0, beat_local_t * 3.0) * math.pi * 0.5)
        zoom = 1.0 + 0.08 * ease
    elif beat_name == "takeaway":
        zoom = 1.03
    else:
        zoom = 1.0

    # Recurring male stick-figure host
    hx, hy = draw_host_pillow(
        draw,
        cx=FRAMING.host_x,
        feet_y=FRAMING.host_feet_y,
        beat_name=beat_name,
        beat_local_t=beat_local_t,
        t_sec=t_sec,
        mouth_shape=mouth_shape,
        scale=s,
        zoom=zoom,
        show_heart=show_heart,
    )

    # Beat props & sparkles
    if beat_name == "hook":
        _draw_question_bubble(draw, hx, hy, t_sec, s)
    else:
        _draw_beat_sparkles(draw, hx, hy, beat_name, t_sec, s)

    # Top pill badge (name / source / takeaway quote)
    if badge_text:
        pill_bg = PALETTE.pill_gold if beat_name == "takeaway" else PALETTE.pill_bg
        _draw_pill_text(
            draw,
            text=badge_text,
            lang=lang,
            center_y=FRAMING.top_pill_y,
            max_width=FRAMING.top_pill_max_width,
            canvas_w=w,
            scale=s,
            bg_color=pill_bg,
            text_color=PALETTE.pill_text,
            border_color=PALETTE.outline,
            font_size=28,
            accent_dot=(beat_name != "takeaway"),
            accent_color=PALETTE.pill_accent,
        )

    # Bottom safe-zone caption pill
    if caption_text:
        _draw_pill_text(
            draw,
            text=caption_text,
            lang=lang,
            center_y=FRAMING.caption_y,
            max_width=FRAMING.caption_max_width,
            canvas_w=w,
            scale=s,
            bg_color=PALETTE.caption_bg,
            text_color=PALETTE.caption_text,
            border_color=PALETTE.outline,
            font_size=29,
            accent_dot=False,
        )

    # Downsample to exact target resolution (720x1280) with Lanczos anti-aliasing
    final_img = img.resize((w, h), Image.Resampling.LANCZOS)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(output_path, format="PNG")
    return output_path
