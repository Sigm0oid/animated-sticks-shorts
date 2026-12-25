# animated-sticks-shorts

Reusable programmatic 2D Flash-style vertical stick-figure Shorts engine **+ daily GitHub Actions pipeline powered by Gemini**.

![Character Reference Sheet](assets/character_sheet.png)

## What's Inside
- **Fixed Brand Character & Room**: Modern male stick-figure narrator host, warm beige room, diagonal mauve bands, muted crimson door, salmon baseboard, cream floor with ochre stripe, thick ~12px rounded outlines.
- **24 fps RMS Lip-Sync**: Extracts the RMS amplitude envelope from generated WAV audio to drive `closed`, `small`, `medium`, and `wide` mouth shapes frame-by-frame.
- **Bilingual EN & Connected RTL AR**: Primary **PyCairo + PangoCairo** backend (`--backend cairo`) for HarfBuzz RTL Arabic shaping, plus a 2× supersampled **Pillow + arabic-reshaper/bidi** fallback (`--backend pillow`).
- **4-Beat Storyboard (10–15s)**: Hook (`?` bubble) → Reveal (punch-zoom + sparkles) → Source/context → Takeaway (hand over heart + `~0.55s` hold).
- **Automated Visual QA**: Generates `2×2` contact sheet PNGs (`qa_contact_sheet_en.png`, `qa_contact_sheet_ar.png`) and verifies `10–15s` duration with `ffprobe`.
- **Daily GitHub Actions Workflow**: Runs on a daily `cron` schedule, calls **Gemini** (`google-genai`) to generate a new non-repeated episode from `episodes_log.json`, renders both languages, uploads artifacts, commits `episodes_log.json`, and publishes to YouTube Shorts & TikTok when secrets are configured.

## Quick Start (Local)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Check environment, fonts, ffmpeg, and active render backend
python scripts/verify_setup.py

# Render an episode from a JSON spec
python scripts/render_episode.py \
  use-cases/sahaba-daily-bilingual/episode_spec.example.json \
  --out-dir episodes/2026-12-25_bilal-footsteps-in-paradise
```

## Daily Automation via GitHub Actions
See [`docs/GITHUB_ACTIONS.md`](docs/GITHUB_ACTIONS.md) for configuring:
1. Required secret: `GEMINI_API_KEY`
2. Optional social publishing secrets: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`, `TIKTOK_ACCESS_TOKEN`
3. Trigger manually anytime from **Actions → Daily Animated Sticks Short → Run workflow**.

## Documentation
- [`docs/CHARACTER.md`](docs/CHARACTER.md) — character model sheet, proportions, expressions, lip-sync shapes
- [`docs/FRAMING.md`](docs/FRAMING.md) — `720×1280` safe zones, room palette, typography & RTL rules
- [`docs/AUDIO_AND_QA.md`](docs/AUDIO_AND_QA.md) — voice direction, RMS lip-sync, QA contact sheets
- [`docs/GITHUB_ACTIONS.md`](docs/GITHUB_ACTIONS.md) — daily Gemini + render + publish workflow setup
- [`use-cases/README.md`](use-cases/README.md) — how to plug in new series prompts (Sahaba Shorts is just one use case!)
