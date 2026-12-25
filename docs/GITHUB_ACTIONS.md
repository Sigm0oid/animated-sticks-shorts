# Daily GitHub Actions Workflow (Gemini + Auto-Render + Social Publish)

The workflow in [`.github/workflows/daily-short.yml`](../.github/workflows/daily-short.yml) runs **daily at `09:00 UTC`** (and manually via **Actions → Run workflow**).

## Required Secret
| Secret | Purpose |
| :--- | :--- |
| `GEMINI_API_KEY` | Calls Gemini (`scripts/generate_episode_with_gemini.py`) to research a non-repeated fact and produce the bilingual episode JSON spec. |

## Optional Social Publishing Secrets
If omitted, the workflow cleanly skips upload and still saves the full episode package (`video_en.mp4`, `video_ar.mp4`, WAVs, scripts, QA contact sheets, `metadata.json`) as a GitHub Actions Artifact.

| Secret | Purpose |
| :--- | :--- |
| `YOUTUBE_CLIENT_ID` | YouTube Data API v3 OAuth client ID |
| `YOUTUBE_CLIENT_SECRET` | YouTube Data API v3 OAuth client secret |
| `YOUTUBE_REFRESH_TOKEN` | Refresh token with `youtube.upload` scope |
| `TIKTOK_ACCESS_TOKEN` | TikTok Content Posting API access token |

## Optional Repository Variables
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model used to generate episode specs |
| `YOUTUBE_PRIVACY_STATUS` | `public` | `public`, `unlisted`, or `private` |
| `TIKTOK_PRIVACY_LEVEL` | `PUBLIC_TO_EVERYONE` | TikTok post privacy setting |

## Switching Use Cases
Pass any prompt file via `workflow_dispatch` (`prompt_file`), or change the default path in `.github/workflows/daily-short.yml`.
