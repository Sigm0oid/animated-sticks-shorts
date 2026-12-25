# Framing, Room & Safe Zones (`720×1280` Vertical 9:16)

All videos target **YouTube Shorts** and **TikTok** vertical framing at `720×1280`, `24 fps`, `H.264 (yuv420p) + AAC (128 kbps)`, `+faststart`.

## Fixed Room Background
- **Warm beige wall**: `#EDE0C8`
- **Soft diagonal mauve wall bands**: `#D4BFC4` and `#E0CFCC`
- **Muted crimson door panel (right side)**: `#9E484A` (inner panel `#8A3B3D`, trim `#763334`, brass knob `#E3B860`)
- **Salmon baseboard**: `#DB9480`
- **Cream floor**: `#F2E8D4`
- **Ochre floor stripe**: `#D6A65C`

## Safe Zones
- **Top pill badge**: centered at `y = 165 px`, max width `620 px` (clears YouTube Shorts/TikTok top UI).
- **Host anchor**: centered at `x = 345 px`, feet at `y = 955 px` (slightly left of the right-side door and clear of right-side action buttons).
- **Bottom caption pill**: centered at `y = 1095 px`, max width `620 px` (cleanly below the host's shoes and ochre stripe, above bottom title/description overlay).
- **Side margin**: `50 px` minimum padding left & right.

## Typography & Arabic RTL Rules
- **Primary backend (`--backend cairo`)**: PyCairo + PangoCairo with HarfBuzz shaping and `Noto Naskh Arabic Bold` for connected RTL Arabic.
- **Fallback backend (`--backend pillow`)**: 2× supersampled Pillow rendering with `arabic-reshaper` + `python-bidi` (`GeezaPro` / `SFArabic` on macOS, `NotoNaskhArabic` on Linux).
- **Avoid single-glyph ligatures**: Never render `ﷺ` (`U+FDFA`) directly; `engine/overlays.py` automatically replaces it with `صلى الله عليه وسلم` (Arabic) or `peace be upon him` (English).
