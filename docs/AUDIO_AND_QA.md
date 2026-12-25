# Storyboard, Audio & QA Guide

## Target Duration
- Strictly **10 to 15 seconds** (verified by `ffprobe` / `ffmpeg`).
- Default tail hold: `0.55 s` silence appended to the end of each voiceover so the final takeaway beat breathes cleanly.

## Script Density
- **English**: ~24–33 words (natural, engaging young-adult male storyteller).
- **Arabic (MSA / فصحى)**: ~20–30 words with light diacritics where helpful for pronunciation.

## Voice Direction & Fallback
- Primary TTS: `edge-tts`
  - English: `en-US-AndrewNeural` (clean, dry, warm young-adult male)
  - Arabic: `ar-SA-HamedNeural` (clean, dry, warm MSA male)
- Transient 503/network failures automatically retry once after 2 seconds.
- On macOS local runs, optional fallback to `say` (`Daniel` / `Majed`). Disabled in CI (`--no-say-fallback`) so missing audio fails loudly rather than shipping mute video.

## Lip-Sync Pipeline
1. Decode WAV to mono 24 kHz PCM16.
2. Compute per-frame RMS energy at `24 fps`.
3. Normalize robustly by the 95th percentile of active frames.
4. Smooth temporally (`[0.2, 0.6, 0.2]`).
5. Quantize into `closed`, `small`, `medium`, or `wide`.

## Visual QA Contact Sheet
Every render automatically generates a `2×2` contact sheet PNG for each language:
- `qa_contact_sheet_en.png`
- `qa_contact_sheet_ar.png`

Inspect all 4 beats to confirm:
- Zero missing font glyphs (tofu boxes).
- Properly connected RTL Arabic text.
- No clipped or overlapping pill badges or captions.
- Crisp black mouth outlines across lip-sync shapes.
