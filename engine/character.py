"""Recurring modern male stick-figure narrator host (fixed brand identity)."""

from __future__ import annotations

import math
from typing import Tuple

from PIL import ImageDraw

from .config import FRAMING, PALETTE


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _draw_thick_line(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    width: float,
    color: Tuple[int, int, int],
) -> None:
    """Draw a rounded-cap thick stroke (Flash-style stick limb)."""
    draw.line([p0, p1], fill=color, width=max(1, int(round(width))))
    r = width / 2.0
    for px, py in (p0, p1):
        draw.ellipse([px - r, py - r, px + r, py + r], fill=color)


def _draw_sparkle(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: Tuple[int, int, int],
    outline: Tuple[int, int, int],
    scale: float,
) -> None:
    """Draw a 4-point golden sparkle star."""
    inner = radius * 0.30
    pts = []
    for i in range(8):
        angle = i * math.pi / 4.0 - math.pi / 2.0
        r = radius if i % 2 == 0 else inner
        pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    draw.polygon(pts, fill=color, outline=outline)


def _draw_heart(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    color: Tuple[int, int, int],
    outline: Tuple[int, int, int],
    outline_w: int,
) -> None:
    """Draw a small stylized heart icon near the takeaway gesture."""
    r = size * 0.32
    draw.ellipse([cx - r * 1.65, cy - r * 1.2, cx + r * 0.25, cy + r * 0.7], fill=color, outline=outline, width=outline_w)
    draw.ellipse([cx - r * 0.25, cy - r * 1.2, cx + r * 1.65, cy + r * 0.7], fill=color, outline=outline, width=outline_w)
    pts = [
        (cx - r * 1.5, cy - r * 0.05),
        (cx + r * 1.5, cy - r * 0.05),
        (cx, cy + size * 0.78),
    ]
    draw.polygon(pts, fill=color)
    draw.line([(cx - r * 1.5, cy + r * 0.05), (cx, cy + size * 0.78), (cx + r * 1.5, cy + r * 0.05)], fill=outline, width=outline_w)


def _draw_mouth(
    draw: ImageDraw.ImageDraw,
    mx: float,
    my: float,
    mouth_shape: str,
    beat_name: str,
    scale: float,
    lw: int,
) -> None:
    """Draw crisp black-outlined lip-sync mouth shapes (closed/small/medium/wide)."""
    if mouth_shape == "closed":
        if beat_name == "hook":
            # Curious slight smirk
            draw.arc(
                [mx - 24 * scale, my - 10 * scale, mx + 24 * scale, my + 16 * scale],
                start=20,
                end=150,
                fill=PALETTE.outline,
                width=max(3, int(round(7 * scale))),
            )
        else:
            # Warm friendly smile
            draw.arc(
                [mx - 30 * scale, my - 16 * scale, mx + 30 * scale, my + 20 * scale],
                start=15,
                end=165,
                fill=PALETTE.outline,
                width=max(3, int(round(7 * scale))),
            )
        return

    dims = {
        "small": (24 * scale, 15 * scale),
        "medium": (32 * scale, 24 * scale),
        "wide": (38 * scale, 34 * scale),
    }
    rx, ry = dims.get(mouth_shape, dims["small"])
    # Outer dark mouth oval
    draw.ellipse(
        [mx - rx, my - ry * 0.45, mx + rx, my + ry],
        fill=PALETTE.mouth_inside,
        outline=PALETTE.outline,
        width=max(3, int(round(7 * scale))),
    )
    # Soft tongue inside medium/wide mouths
    if mouth_shape in ("medium", "wide"):
        tx = rx * 0.56
        ty = ry * 0.40
        draw.ellipse(
            [mx - tx, my + ry * 0.25, mx + tx, my + ry * 0.88],
            fill=PALETTE.tongue,
        )
    # Re-stroke upper lip crisply for clean Flash look
    draw.arc(
        [mx - rx, my - ry * 0.45, mx + rx, my + ry],
        start=0,
        end=360,
        fill=PALETTE.outline,
        width=max(3, int(round(6 * scale))),
    )


def _draw_hair_and_ears(
    draw: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    hr: float,
    scale: float,
    lw: int,
) -> None:
    """Draw neat short dark brown hair and small side ears (drawn behind/around head)."""
    er = FRAMING.ear_radius * scale
    # Side ears
    for side in (-1, 1):
        ex = hx + side * (hr * 0.96)
        ey = hy + hr * 0.05
        draw.ellipse(
            [ex - er, ey - er * 1.15, ex + er, ey + er * 1.15],
            fill=PALETTE.skin,
            outline=PALETTE.outline,
            width=lw,
        )


def _draw_hair_cap(
    draw: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    hr: float,
    scale: float,
    lw: int,
) -> None:
    """Draw neat short dark brown hair cap on top of the oversized white head."""
    # Main hair cap dome covering upper ~38% of head
    cap_top = hy - hr * 1.10
    cap_bottom = hy - hr * 0.16
    cap_left = hx - hr * 1.01
    cap_right = hx + hr * 1.01

    pts = [
        (cap_left + hr * 0.05, hy - hr * 0.08),
        (cap_left - hr * 0.01, hy - hr * 0.48),
        (hx - hr * 0.72, hy - hr * 0.92),
        (hx - hr * 0.25, cap_top - hr * 0.03),
        (hx + hr * 0.28, cap_top),
        (hx + hr * 0.74, hy - hr * 0.88),
        (cap_right + hr * 0.02, hy - hr * 0.46),
        (cap_right - hr * 0.04, hy - hr * 0.08),
        # Soft neat hairline scallop
        (hx + hr * 0.74, cap_bottom - hr * 0.26),
        (hx + hr * 0.35, cap_bottom - hr * 0.36),
        (hx - hr * 0.08, cap_bottom - hr * 0.22),
        (hx - hr * 0.50, cap_bottom - hr * 0.38),
        (hx - hr * 0.78, cap_bottom - hr * 0.20),
    ]
    draw.polygon(pts, fill=PALETTE.hair)
    # Subtle warm highlight arc
    draw.arc(
        [hx - hr * 0.62, cap_top + hr * 0.16, hx + hr * 0.56, hy - hr * 0.30],
        start=205,
        end=318,
        fill=PALETTE.hair_highlight,
        width=max(2, int(round(10 * scale))),
    )
    # Thick outline along hair silhouette
    for i in range(len(pts)):
        p0 = pts[i]
        p1 = pts[(i + 1) % len(pts)]
        _draw_thick_line(draw, p0, p1, max(4, lw * 0.78), PALETTE.outline)


def draw_host_pillow(
    draw: ImageDraw.ImageDraw,
    *,
    cx: float,
    feet_y: float,
    beat_name: str,
    beat_local_t: float,
    t_sec: float,
    mouth_shape: str,
    scale: float = 1.0,
    zoom: float = 1.0,
    show_heart: bool = False,
) -> Tuple[float, float]:
    """Render the recurring male stick-figure narrator host.

    Returns (head_center_x, head_center_y) in scaled pixel coordinates for bubbles/sparkles.
    """
    eff = scale * zoom
    lw = max(3, int(round(FRAMING.outline_width * eff)))

    # Gentle living idle breathing bob
    bob = math.sin(t_sec * 3.1) * 4.5 * eff
    if beat_name == "reveal":
        bob += math.sin(min(1.0, beat_local_t * 2.5) * math.pi) * -14.0 * eff

    # Anchor coordinates
    x = cx * scale
    fy = feet_y * scale

    leg_len = FRAMING.leg_length * eff
    torso_h = FRAMING.torso_height * eff
    torso_w = FRAMING.torso_width * eff
    neck_h = FRAMING.neck_length * eff
    hr = FRAMING.head_radius * eff
    hip_y = fy - leg_len + bob * 0.35
    shoulder_y = hip_y - torso_h + bob * 0.65
    head_y = shoulder_y - neck_h - hr * 0.90 + bob

    # Slight curious head tilt on hook beat
    head_offset_x = 0.0
    if beat_name == "hook":
        head_offset_x = -8.0 * eff * math.sin(min(1.0, beat_local_t * 1.8) * math.pi * 0.5)
    elif beat_name == "source":
        head_offset_x = 4.0 * eff * math.sin(t_sec * 2.0)

    hx = x + head_offset_x

    # 1. Soft floor shadow
    sh_rx = 92 * eff
    sh_ry = 18 * eff
    draw.ellipse([x - sh_rx, fy - sh_ry * 0.4, x + sh_rx, fy + sh_ry], fill=PALETTE.shadow)

    # 2. Black stick legs & rounded shoes
    spread = FRAMING.leg_spread * eff
    for side in (-1, 1):
        hip_pt = (x + side * spread * 0.72, hip_y - 10 * eff)
        foot_pt = (x + side * spread * 1.05, fy)
        _draw_thick_line(draw, hip_pt, foot_pt, lw, PALETTE.outline)
        shoe_dir = side * 18 * eff
        draw.ellipse(
            [foot_pt[0] - 16 * eff + shoe_dir * 0.3, fy - 12 * eff, foot_pt[0] + 24 * eff + shoe_dir * 0.4, fy + 10 * eff],
            fill=PALETTE.outline,
        )

    # 3. White crewneck shirt / tunic (with subtle contour shade)
    torso_left = x - torso_w * 0.5
    torso_right = x + torso_w * 0.5
    torso_top = shoulder_y
    torso_bottom = hip_y + 10 * eff
    draw.rounded_rectangle(
        [torso_left, torso_top, torso_right, torso_bottom],
        radius=36 * eff,
        fill=PALETTE.shirt,
        outline=PALETTE.outline,
        width=lw,
    )
    # Subtle inner bottom shade
    draw.rounded_rectangle(
        [torso_left + 12 * eff, torso_bottom - 34 * eff, torso_right - 12 * eff, torso_bottom - 8 * eff],
        radius=12 * eff,
        fill=PALETTE.shirt_shade,
    )
    # Crewneck collar curve
    draw.arc(
        [x - 34 * eff, torso_top - 16 * eff, x + 34 * eff, torso_top + 26 * eff],
        start=10,
        end=170,
        fill=PALETTE.outline,
        width=max(3, int(round(8 * eff))),
    )

    # 4. Neck connector
    draw.rectangle(
        [x - 16 * eff, shoulder_y - neck_h - 6 * eff, x + 16 * eff, shoulder_y + 4 * eff],
        fill=PALETTE.skin,
    )
    draw.line([(x - 16 * eff, shoulder_y - neck_h), (x - 16 * eff, shoulder_y + 2 * eff)], fill=PALETTE.outline, width=max(3, int(round(lw * 0.85))))
    draw.line([(x + 16 * eff, shoulder_y - neck_h), (x + 16 * eff, shoulder_y + 2 * eff)], fill=PALETTE.outline, width=max(3, int(round(lw * 0.85))))

    # 5. Stick arms per animation beat
    l_sh = (torso_left + 10 * eff, shoulder_y + 28 * eff)
    r_sh = (torso_right - 10 * eff, shoulder_y + 28 * eff)
    wave_s = math.sin(t_sec * 3.8)

    if beat_name == "hook":
        # Left arm relaxed on hip, right arm bent up to chin (thinking pose)
        l_el = (l_sh[0] - 42 * eff, l_sh[1] + 74 * eff)
        l_ha = (torso_left + 4 * eff, hip_y - 26 * eff)
        r_el = (r_sh[0] + 58 * eff, r_sh[1] + 46 * eff)
        r_ha = (hx + 60 * eff, head_y + hr * 0.78 + wave_s * 3.0 * eff)
    elif beat_name == "reveal":
        # Open welcoming arms outward + slight bounce
        l_el = (l_sh[0] - 68 * eff, l_sh[1] + 22 * eff)
        l_ha = (l_sh[0] - 126 * eff, l_sh[1] - 32 * eff + wave_s * 8 * eff)
        r_el = (r_sh[0] + 68 * eff, r_sh[1] + 22 * eff)
        r_ha = (r_sh[0] + 126 * eff, r_sh[1] - 32 * eff - wave_s * 8 * eff)
    elif beat_name == "source":
        # Calm presenting gesture (left relaxed down, right slightly raised outward)
        l_el = (l_sh[0] - 28 * eff, l_sh[1] + 84 * eff)
        l_ha = (l_sh[0] - 20 * eff, l_sh[1] + 160 * eff)
        r_el = (r_sh[0] + 58 * eff, r_sh[1] + 44 * eff)
        r_ha = (r_sh[0] + 112 * eff, r_sh[1] + 6 * eff + wave_s * 5 * eff)
    else:
        # Takeaway: warm hand over heart, left hand relaxed warmly
        l_el = (l_sh[0] - 32 * eff, l_sh[1] + 82 * eff)
        l_ha = (l_sh[0] - 26 * eff, l_sh[1] + 158 * eff)
        r_el = (r_sh[0] + 46 * eff, r_sh[1] + 72 * eff)
        r_ha = (x + 8 * eff, shoulder_y + 72 * eff)

    for sh, el, ha in ((l_sh, l_el, l_ha), (r_sh, r_el, r_ha)):
        _draw_thick_line(draw, sh, el, lw, PALETTE.outline)
        _draw_thick_line(draw, el, ha, lw, PALETTE.outline)
        hand_r = 13 * eff
        draw.ellipse(
            [ha[0] - hand_r, ha[1] - hand_r, ha[0] + hand_r, ha[1] + hand_r],
            fill=PALETTE.skin,
            outline=PALETTE.outline,
            width=max(3, int(round(lw * 0.72))),
        )

    if show_heart:
        _draw_heart(
            draw,
            x - 16 * eff,
            shoulder_y + 58 * eff + math.sin(t_sec * 4.5) * 3 * eff,
            24 * eff,
            PALETTE.heart,
            PALETTE.outline,
            max(2, int(round(4 * eff))),
        )

    # 6. Side ears (behind head contour)
    _draw_hair_and_ears(draw, hx, head_y, hr, eff, lw)

    # 7. Oversized round white head
    draw.ellipse(
        [hx - hr, head_y - hr, hx + hr, head_y + hr],
        fill=PALETTE.skin,
        outline=PALETTE.outline,
        width=lw,
    )

    # Subtle warm cheek tint on warm takeaway/reveal
    if beat_name in ("reveal", "takeaway"):
        for side in (-1, 1):
            bx = hx + side * hr * 0.50
            by = head_y + hr * 0.24
            draw.ellipse([bx - 16 * eff, by - 9 * eff, bx + 16 * eff, by + 9 * eff], fill=PALETTE.blush)

    # 8. Neat short dark brown hair cap
    _draw_hair_cap(draw, hx, head_y, hr, eff, lw)

    # 9. Eyes (simple crisp dark ovals, NO eyelashes) with periodic blink
    blink_cycle = t_sec % 3.6
    is_blinking = 3.42 <= blink_cycle <= 3.55
    eye_y = head_y + hr * 0.04
    eye_dx = hr * 0.34
    for side in (-1, 1):
        ex = hx + side * eye_dx
        if is_blinking:
            _draw_thick_line(
                draw,
                (ex - 13 * eff, eye_y),
                (ex + 13 * eff, eye_y),
                max(3, 8 * eff),
                PALETTE.outline,
            )
        else:
            er_x = 11 * eff
            er_y = 14 * eff
            draw.ellipse([ex - er_x, eye_y - er_y, ex + er_x, eye_y + er_y], fill=PALETTE.outline)
            # Tiny bright eye glint
            draw.ellipse([ex - 4 * eff, eye_y - 7 * eff, ex + 2 * eff, eye_y - 1 * eff], fill=PALETTE.skin)

    # 10. Bold expressive eyebrows (no eyelashes)
    brow_y = eye_y - 32 * eff
    brow_w = max(4, 11 * eff)
    if beat_name == "hook":
        # One eyebrow raised curiously
        _draw_thick_line(draw, (hx - eye_dx - 18 * eff, brow_y + 4 * eff), (hx - eye_dx + 16 * eff, brow_y + 2 * eff), brow_w, PALETTE.outline)
        _draw_thick_line(draw, (hx + eye_dx - 16 * eff, brow_y - 10 * eff), (hx + eye_dx + 18 * eff, brow_y - 4 * eff), brow_w, PALETTE.outline)
    elif beat_name == "reveal":
        # Joyfully lifted eyebrows
        _draw_thick_line(draw, (hx - eye_dx - 18 * eff, brow_y - 8 * eff), (hx - eye_dx + 16 * eff, brow_y - 12 * eff), brow_w, PALETTE.outline)
        _draw_thick_line(draw, (hx + eye_dx - 16 * eff, brow_y - 12 * eff), (hx + eye_dx + 18 * eff, brow_y - 8 * eff), brow_w, PALETTE.outline)
    elif beat_name == "takeaway":
        # Warm relaxed brows
        _draw_thick_line(draw, (hx - eye_dx - 17 * eff, brow_y - 2 * eff), (hx - eye_dx + 16 * eff, brow_y - 5 * eff), brow_w, PALETTE.outline)
        _draw_thick_line(draw, (hx + eye_dx - 16 * eff, brow_y - 5 * eff), (hx + eye_dx + 17 * eff, brow_y - 2 * eff), brow_w, PALETTE.outline)
    else:
        # Neutral calm storytelling brows
        _draw_thick_line(draw, (hx - eye_dx - 17 * eff, brow_y), (hx - eye_dx + 16 * eff, brow_y - 2 * eff), brow_w, PALETTE.outline)
        _draw_thick_line(draw, (hx + eye_dx - 16 * eff, brow_y - 2 * eff), (hx + eye_dx + 17 * eff, brow_y), brow_w, PALETTE.outline)

    # 11. Lip-sync mouth
    mouth_y = head_y + hr * 0.44
    _draw_mouth(draw, hx, mouth_y, mouth_shape, beat_name, eff, lw)

    return (hx, head_y)
