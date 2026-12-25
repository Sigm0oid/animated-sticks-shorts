"""Warm beige room background renderer (shared framing & palette)."""

from __future__ import annotations

from typing import Tuple

from PIL import ImageDraw

from .config import FRAMING, PALETTE


def _s(v: float, scale: float) -> float:
    return v * scale


def draw_room_pillow(draw: ImageDraw.ImageDraw, width: int, height: int, scale: float = 1.0) -> None:
    """Draw the fixed brand warm beige room onto a Pillow ImageDraw surface."""
    w = int(round(width * scale))
    h = int(round(height * scale))
    floor_y = _s(FRAMING.floor_y, scale)
    bb_h = _s(FRAMING.baseboard_height, scale)

    # 1. Warm beige base wall
    draw.rectangle([0, 0, w, int(floor_y)], fill=PALETTE.wall_base)

    # 2. Soft diagonal mauve wall bands
    bands = [
        ([(-120, 0), (190, 0), (-120, 420)], PALETTE.wall_band),
        ([(210, 0), (390, 0), (-80, 650), (-80, 460)], PALETTE.wall_band_light),
        ([(450, 0), (620, 0), (70, 900), (-60, 900)], PALETTE.wall_band),
        ([(640, 120), (760, 120), (340, 900), (220, 900)], PALETTE.wall_band_light),
    ]
    for pts, color in bands:
        scaled_pts = [(_s(x, scale), _s(y, scale)) for x, y in pts]
        draw.polygon(scaled_pts, fill=color)

    # 3. Muted crimson door panel on the right
    dx = _s(FRAMING.door_x, scale)
    dy = _s(FRAMING.door_y, scale)
    dw = _s(FRAMING.door_w, scale)
    dh = _s(FRAMING.door_h, scale)
    frame_pad = _s(12, scale)
    lw = max(2, int(round(_s(6, scale))))

    # Outer frame
    draw.rounded_rectangle(
        [dx - frame_pad, dy - frame_pad, dx + dw + frame_pad, dy + dh + 4],
        radius=_s(8, scale),
        fill=PALETTE.door_frame,
        outline=PALETTE.outline,
        width=lw,
    )
    # Main door slab
    draw.rectangle(
        [dx, dy, dx + dw, dy + dh],
        fill=PALETTE.door_fill,
        outline=PALETTE.outline,
        width=lw,
    )
    # Upper and lower recessed panels
    px_pad = _s(24, scale)
    panel_w = dw - 2 * px_pad
    draw.rounded_rectangle(
        [dx + px_pad, dy + _s(40, scale), dx + px_pad + panel_w, dy + _s(260, scale)],
        radius=_s(8, scale),
        fill=PALETTE.door_inner,
        outline=PALETTE.outline,
        width=max(2, int(round(_s(4, scale)))),
    )
    draw.rounded_rectangle(
        [dx + px_pad, dy + _s(300, scale), dx + px_pad + panel_w, dy + dh - _s(45, scale)],
        radius=_s(8, scale),
        fill=PALETTE.door_inner,
        outline=PALETTE.outline,
        width=max(2, int(round(_s(4, scale)))),
    )
    # Brass doorknob
    kx = dx + _s(28, scale)
    ky = dy + _s(318, scale)
    kr = _s(12, scale)
    draw.ellipse(
        [kx - kr, ky - kr, kx + kr, ky + kr],
        fill=PALETTE.door_knob,
        outline=PALETTE.outline,
        width=max(2, int(round(_s(4, scale)))),
    )

    # 4. Salmon baseboard
    draw.rectangle(
        [0, floor_y - bb_h, w, floor_y],
        fill=PALETTE.baseboard,
    )
    draw.line([(0, floor_y - bb_h), (w, floor_y - bb_h)], fill=PALETTE.outline, width=max(2, int(round(_s(5, scale)))))

    # 5. Cream floor
    draw.rectangle([0, floor_y, w, h], fill=PALETTE.floor_base)
    draw.line([(0, floor_y), (w, floor_y)], fill=PALETTE.outline, width=max(2, int(round(_s(6, scale)))))

    # 6. Ochre floor stripe
    sy = _s(FRAMING.floor_stripe_y, scale)
    sh = _s(FRAMING.floor_stripe_height, scale)
    draw.rectangle([0, sy, w, sy + sh], fill=PALETTE.floor_stripe)
    draw.line([(0, sy), (w, sy)], fill=PALETTE.outline, width=max(1, int(round(_s(3, scale)))))
    draw.line([(0, sy + sh), (w, sy + sh)], fill=PALETTE.outline, width=max(1, int(round(_s(3, scale)))))
