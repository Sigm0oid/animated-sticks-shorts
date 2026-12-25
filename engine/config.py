"""Canvas, palette, framing, typography, and character proportions."""

from dataclasses import dataclass, field
from typing import Tuple

RGB = Tuple[float, float, float]
RGBA = Tuple[float, float, float, float]


def rgb255(r: int, g: int, b: int) -> Tuple[int, int, int]:
    return (r, g, b)


def hex_to_rgb255(value: str) -> Tuple[int, int, int]:
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def rgb255_to_norm(c: Tuple[int, int, int]) -> RGB:
    return (c[0] / 255.0, c[1] / 255.0, c[2] / 255.0)


@dataclass(frozen=True)
class VideoSpec:
    width: int = 720
    height: int = 1280
    fps: int = 24
    min_duration: float = 10.0
    max_duration: float = 15.0
    audio_bitrate: str = "128k"
    crf: int = 20
    preset: str = "medium"
    pixel_format: str = "yuv420p"


@dataclass(frozen=True)
class Palette:
    # Warm beige room background
    wall_base: Tuple[int, int, int] = (237, 224, 200)        # Warm beige
    wall_band: Tuple[int, int, int] = (212, 191, 196)        # Soft diagonal mauve wall band
    wall_band_light: Tuple[int, int, int] = (224, 207, 204)  # Secondary subtle band
    door_fill: Tuple[int, int, int] = (158, 72, 74)          # Muted crimson door panel (right)
    door_inner: Tuple[int, int, int] = (138, 59, 61)         # Inner recessed door panel
    door_frame: Tuple[int, int, int] = (118, 51, 52)         # Door trim
    door_knob: Tuple[int, int, int] = (227, 184, 96)         # Brass knob
    baseboard: Tuple[int, int, int] = (219, 148, 128)        # Salmon baseboard
    floor_base: Tuple[int, int, int] = (242, 232, 212)       # Cream floor
    floor_stripe: Tuple[int, int, int] = (214, 166, 92)      # Ochre floor stripe
    shadow: Tuple[int, int, int] = (176, 152, 132)           # Soft floor shadow

    # Recurring male stick-figure narrator host
    outline: Tuple[int, int, int] = (24, 20, 22)             # Crisp near-black outline
    skin: Tuple[int, int, int] = (255, 255, 255)             # Oversized round white head
    hair: Tuple[int, int, int] = (68, 43, 31)                # Neat short dark brown hair
    hair_highlight: Tuple[int, int, int] = (98, 66, 48)      # Subtle warm hair sheen
    shirt: Tuple[int, int, int] = (250, 250, 248)            # White crewneck shirt / tunic
    shirt_shade: Tuple[int, int, int] = (226, 226, 222)      # Soft shirt contour shade
    mouth_inside: Tuple[int, int, int] = (138, 46, 52)       # Deep warm mouth interior
    tongue: Tuple[int, int, int] = (214, 108, 112)           # Soft tongue accent
    blush: Tuple[int, int, int] = (246, 198, 194)            # Very subtle warm cheek tint

    # UI overlays & accents
    pill_bg: Tuple[int, int, int] = (255, 250, 240)          # Warm cream pill background
    pill_accent: Tuple[int, int, int] = (158, 72, 74)        # Muted crimson badge accent
    pill_gold: Tuple[int, int, int] = (232, 180, 68)         # Golden highlight / sparkles
    pill_text: Tuple[int, int, int] = (32, 26, 28)           # Dark ink text
    caption_bg: Tuple[int, int, int] = (28, 22, 24)          # High-contrast caption pill
    caption_text: Tuple[int, int, int] = (255, 252, 245)     # Crisp warm white text
    bubble_bg: Tuple[int, int, int] = (255, 252, 244)        # Floating ? bubble
    sparkle: Tuple[int, int, int] = (245, 196, 72)           # Golden sparkle stars
    heart: Tuple[int, int, int] = (204, 72, 78)              # Optional warm takeaway accent


@dataclass(frozen=True)
class Framing:
    # Vertical safe zones for YouTube Shorts & TikTok (720x1280)
    top_pill_y: int = 165               # Below top UI bar
    top_pill_max_width: int = 620
    caption_y: int = 1095               # Cleanly below host shoes & ochre stripe, above Shorts/TikTok UI
    caption_max_width: int = 620
    side_margin: int = 50               # Keep right side clear of action buttons too

    # Room horizon geometry
    floor_y: int = 900
    baseboard_height: int = 44
    floor_stripe_y: int = 995
    floor_stripe_height: int = 24
    door_x: int = 515
    door_y: int = 265
    door_w: int = 185
    door_h: int = 591

    # Host placement (centered slightly left of the right-side door)
    host_x: float = 345.0
    host_feet_y: float = 955.0

    # Character proportions (bold Flash-style outlines)
    outline_width: float = 12.0
    head_radius: float = 104.0
    ear_radius: float = 20.0
    neck_length: float = 18.0
    torso_width: float = 128.0
    torso_height: float = 192.0
    arm_length_upper: float = 96.0
    arm_length_lower: float = 88.0
    leg_length: float = 178.0
    leg_spread: float = 42.0


VIDEO = VideoSpec()
PALETTE = Palette()
FRAMING = Framing()

# Default beat proportions across total episode duration
DEFAULT_BEATS = (
    ("hook", 0.00, 0.24),       # Curious tilt, thinking hand, floating ? bubble
    ("reveal", 0.24, 0.52),     # Punch-zoom, open welcoming arms, top pill badge + sparkles
    ("source", 0.52, 0.76),     # Calm gesture, source/context pill badge
    ("takeaway", 0.76, 1.00),   # Hand over heart, warm smile, golden sparkles, quote pill, ~0.5s hold
)

# Default TTS voices (edge-tts primary, macOS `say` fallback)
DEFAULT_TTS_VOICES = {
    "en": {
        "edge_voice": "en-US-AndrewNeural",
        "edge_rate": "+2%",
        "say_voice": "Daniel",
        "say_rate": 175,
    },
    "ar": {
        "edge_voice": "ar-SA-HamedNeural",
        "edge_rate": "+0%",
        "say_voice": "Majed",
        "say_rate": 165,
    },
}

FONT_CANDIDATES = {
    "latin_bold": [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ],
    "latin_regular": [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ],
    "arabic_bold": [
        "/System/Library/Fonts/GeezaPro.ttc",
        "/System/Library/Fonts/Supplemental/GeezaPro.ttc",
        "/System/Library/Fonts/SFArabic.ttf",
        "/System/Library/Fonts/Supplemental/ArialHB.ttc",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "arabic_regular": [
        "/System/Library/Fonts/GeezaPro.ttc",
        "/System/Library/Fonts/SFArabic.ttf",
        "/System/Library/Fonts/Supplemental/ArialHB.ttc",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
}
