# Use Cases

`animated-sticks-shorts` is a **topic-agnostic** 2D stick-figure Shorts engine. Each subfolder here defines a prompt template + optional schema examples for a distinct content series.

## Included Use Cases
- [`sahaba-daily-bilingual/`](sahaba-daily-bilingual/PROMPT.md) — Daily bilingual (English & Arabic) verified facts about the Sahaba (Companions of the Prophet peace be upon him), strictly showing only the modern narrator host.

## Adding Your Own Use Case
1. Create `use-cases/<your-series>/PROMPT.md`.
2. Describe topic rules, tone, target language(s), and citation rules.
3. Run locally with `python scripts/generate_episode_with_gemini.py --prompt-file use-cases/<your-series>/PROMPT.md --out /tmp/spec.json` and `python scripts/render_episode.py /tmp/spec.json --out-dir episodes/test`.
4. Or trigger `.github/workflows/daily-short.yml` via `workflow_dispatch` with `prompt_file: use-cases/<your-series>/PROMPT.md`.
