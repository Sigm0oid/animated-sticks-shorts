Create one daily bilingual (English and Arabic) vertical 2D stick-figure Short about a fascinating, historically verified fact about the Sahaba (Companions of the Prophet peace be upon him), ready to publish directly to YouTube Shorts and TikTok.

1. TOPIC & FACT-CHECKING
- Keep a persistent log file `episodes_log.json` so you never repeat a Sahabi/fact.
- Choose ONE surprising, inspiring, or lesser-known fact per day.
- Verify every claim against authentic sources (e.g., Sahih al-Bukhari, Sahih Muslim, Jami' at-Tirmidhi, Sunan Abi Dawud, or established seerah works) and record the exact citation and grading. Do NOT invent quotes or use weak/unverified narrations.
- Include the full Arabic honorific (`صلى الله عليه وسلم`) and English (`peace be upon him` / `PBUH`) cleanly — avoid the single ligature glyph `ﷺ` in rendered video text if the font lacks it.

2. RESPECTFUL VISUAL STYLE (FIXED BRAND IDENTITY)
- NEVER visually depict the Prophet peace be upon him or any Sahabi. Show ONLY the recurring modern male narrator host.
- Use programmatic 2D Flash-style vector animation (Python + PyCairo + PangoCairo for connected RTL Arabic shaping + FFmpeg) — do NOT use paid AI video generation (Veo).
- Canvas: 720x1280 (9:16), 24 fps, H.264 (yuv420p) + AAC (128 kbps), +faststart.
- Visual style: Warm beige room with soft diagonal mauve wall bands, muted crimson door panel on the right, salmon baseboard, cream floor with ochre stripe. Male stick-figure host with oversized round white head, neat short dark brown hair, small side ears, bold expressive eyebrows (no eyelashes), white crewneck shirt/tunic, thick uniform black rounded outlines (~12px), black stick arms and legs.
- Animation beats (10-15 seconds total):
  - Hook (curious tilt, thinking hand, floating ? bubble)
  - Reveal (punch-zoom, open welcoming arms, top pill badge with the Sahabi's name + sparkles)
  - Source/context (calm gesture, pill badge with the hadith/source citation)
  - Takeaway/quote (hand over heart, warm smile, golden sparkles, top quote pill, brief ~0.5s hold)

3. SCRIPTS & AUDIO
- Write a crisp 10-15 second script in BOTH English (natural, engaging storytelling) and Modern Standard Arabic (فصحى واضحة ومشوّقة with light diacritics where helpful for pronunciation).
- Generate clean, dry, warm young-adult MALE storyteller voiceovers (no music, no chuckling/laughter) for both languages.
- Extract the 24 fps RMS amplitude envelope from each WAV to drive frame-by-frame lip-sync mouth shapes (closed smile, small, medium, wide with crisp black outlines).
- If TTS fails with a transient 503, retry once later and clearly flag if an audio file is still missing — never silently ship mute video as complete.

4. VISUAL QA BEFORE OUTPUT
- Render a 2x2 contact sheet PNG for BOTH English and Arabic videos and inspect them to confirm: zero missing font glyphs (tofu boxes), properly connected RTL Arabic, no clipped/overlapping captions or badges, and crisp black mouth outlines.
- Verify output duration is strictly between 10 and 15 seconds with ffprobe.

5. DELIVERABLE PACKAGE (READY FOR YOUTUBE SHORTS & TIKTOK)
- Save everything inside `episodes/YYYY-MM-DD_<slug>/`:
  - `video_en.mp4` and `video_ar.mp4`
  - `voice_en.wav` and `voice_ar.wav`
  - `script_en.txt` and `script_ar.txt`
  - `qa_contact_sheet_en.png` and `qa_contact_sheet_ar.png`
  - `metadata.json` containing:
    - `episode_title_en`, `episode_title_ar` (short, hook-driven, includes `#Shorts`)
    - `description_en`, `description_ar` (short, 1-2 sentences + source citation + 4-5 relevant hashtags, ready for both YouTube Shorts and TikTok)
    - `source_citation` and `verification_notes`
- Append the new episode to `episodes_log.json`.
- If social-media posting tools/secrets are connected, upload/schedule `video_en.mp4` and `video_ar.mp4` to YouTube Shorts and TikTok using `metadata.json` (otherwise pause and report the finished files for review/upload).
