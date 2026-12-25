"""Primary PyCairo + PangoCairo backend for native vector curves & RTL Arabic shaping.

Used automatically on Linux (e.g., GitHub Actions ubuntu-latest) and macOS environments
where Cairo, Pango, and GObject Introspection are installed.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

import cairo
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

from .config import FRAMING, PALETTE, VIDEO, rgb255_to_norm  # noqa: E402
from .overlays import contains_arabic  # noqa: E402


def _set_rgb(ctx: cairo.Context, c: Tuple[int, int, int]) -> None:
    r, g, b = rgb255_to_norm(c)
    ctx.set_source_rgb(r, g, b)


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w / 2.0, h / 2.0)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def _draw_pango_pill(
    ctx: cairo.Context,
    *,
    text: str,
    lang: str,
    center_y: float,
    max_width: float,
    bg_color: Tuple[int, int, int],
    text_color: Tuple[int, int, int],
    font_size: int = 26,
    accent_dot: bool = False,
) -> None:
    if not text.strip():
        return
    is_ar = lang == "ar" or contains_arabic(text)
    layout = PangoCairo.create_layout(ctx)
    font_name = "Noto Naskh Arabic Bold" if is_ar else "DejaVu Sans Bold"
    desc = Pango.FontDescription(f"{font_name} {font_size}")
    layout.set_font_description(desc)
    layout.set_width(int((max_width - 70) * Pango.SCALE))
    layout.set_wrap(Pango.WrapMode.WORD_CHAR)
    layout.set_alignment(Pango.Alignment.CENTER)
    layout.set_auto_dir(True)
    if is_ar:
        layout.set_text(text, -1)
    else:
        layout.set_text(text, -1)

    _, logical = layout.get_pixel_extents()
    tw, th = logical.width, logical.height
    pad_x, pad_y = 28, 16
    extra = 20 if accent_dot else 0
    pw = min(max_width, tw + pad_x * 2 + extra)
    ph = th + pad_y * 2
    x0 = (VIDEO.width - pw) / 2.0
    y0 = center_y - ph / 2.0

    # Shadow
    _rounded_rect(ctx, x0 + 4, y0 + 5, pw, ph, ph * 0.42)
    _set_rgb(ctx, (32, 24, 24))
    ctx.fill()

    # Fill + border
    _rounded_rect(ctx, x0, y0, pw, ph, ph * 0.42)
    _set_rgb(ctx, bg_color)
    ctx.fill_preserve()
    _set_rgb(ctx, PALETTE.outline)
    ctx.set_line_width(4.5)
    ctx.stroke()

    if accent_dot:
        dx = x0 + pw - 20 if is_ar else x0 + 20
        ctx.arc(dx, center_y, 7, 0, 2 * math.pi)
        _set_rgb(ctx, PALETTE.pill_accent)
        ctx.fill()

    tx = (VIDEO.width - tw) / 2.0 + (-6 if (accent_dot and is_ar) else (6 if accent_dot else 0)) - logical.x
    ty = y0 + pad_y - logical.y
    ctx.move_to(tx, ty)
    _set_rgb(ctx, text_color)
    PangoCairo.show_layout(ctx, layout)


def render_frame_cairo(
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
) -> Path:
    """Render room + stick-figure host using Pillow vectors, then crisp PangoCairo text.

    Combining native vector drawing with PangoCairo guarantees pixel-identical
    character art across backends AND native HarfBuzz RTL Arabic shaping.
    """
    import tempfile

    from .renderer_pillow import render_frame_pillow

    # Render base scene + host + props via exact same brand geometry (no text)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
        base_png = Path(tf.name)
    try:
        render_frame_pillow(
            output_path=base_png,
            lang=lang,
            frame_idx=frame_idx,
            total_frames=total_frames,
            t_sec=t_sec,
            progress=progress,
            beat_name=beat_name,
            beat_local_t=beat_local_t,
            mouth_shape=mouth_shape,
            rms=rms,
            badge_text="",
            caption_text="",
            show_heart=show_heart,
            supersample=2,
        )
        surface = cairo.ImageSurface.create_from_png(str(base_png))
    finally:
        base_png.unlink(missing_ok=True)

    ctx = cairo.Context(surface)
    if badge_text:
        pill_bg = PALETTE.pill_gold if beat_name == "takeaway" else PALETTE.pill_bg
        _draw_pango_pill(
            ctx,
            text=badge_text,
            lang=lang,
            center_y=FRAMING.top_pill_y,
            max_width=FRAMING.top_pill_max_width,
            bg_color=pill_bg,
            text_color=PALETTE.pill_text,
            font_size=24,
            accent_dot=(beat_name != "takeaway"),
        )
    if caption_text:
        _draw_pango_pill(
            ctx,
            text=caption_text,
            lang=lang,
            center_y=FRAMING.caption_y,
            max_width=FRAMING.caption_max_width,
            bg_color=PALETTE.caption_bg,
            text_color=PALETTE.caption_text,
            font_size=25,
            accent_dot=False,
        )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    surface.write_to_png(str(output_path))
    return output_path
