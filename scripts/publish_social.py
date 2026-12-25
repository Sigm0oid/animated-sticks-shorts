#!/usr/bin/env python3
"""Publish rendered Shorts to YouTube Shorts and/or TikTok when credentials are configured.

Gracefully skips any platform whose secrets are missing so CI workflows remain green
and leave ready-to-publish artifacts for manual review/upload.
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, Optional


def _refresh_youtube_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    data = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
    ).encode("utf-8")
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))["access_token"]


def upload_youtube_short(
    video_path: Path,
    title: str,
    description: str,
    lang: str,
    *,
    privacy_status: str = "public",
) -> Optional[Dict[str, str]]:
    client_id = os.environ.get("YOUTUBE_CLIENT_ID")
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN")
    if not (client_id and client_secret and refresh_token):
        print(f"[youtube:{lang}] Skipped — YOUTUBE_CLIENT_ID/SECRET/REFRESH_TOKEN not set.")
        return None

    access_token = _refresh_youtube_token(client_id, client_secret, refresh_token)
    metadata = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "defaultLanguage": lang,
            "categoryId": "27",  # Education
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    init_req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(metadata).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
            "X-Upload-Content-Length": str(video_path.stat().st_size),
        },
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=30) as resp:
        upload_url = resp.headers["Location"]

    video_bytes = video_path.read_bytes()
    put_req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "video/mp4",
            "Content-Length": str(len(video_bytes)),
        },
        method="PUT",
    )
    with urllib.request.urlopen(put_req, timeout=180) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        video_id = result.get("id", "")
        print(f"[youtube:{lang}] Uploaded: https://youtube.com/shorts/{video_id}")
        return {"platform": "youtube", "lang": lang, "id": video_id}


def upload_tiktok_short(video_path: Path, title: str, lang: str) -> Optional[Dict[str, str]]:
    access_token = os.environ.get("TIKTOK_ACCESS_TOKEN")
    if not access_token:
        print(f"[tiktok:{lang}] Skipped — TIKTOK_ACCESS_TOKEN not set.")
        return None

    size = video_path.stat().st_size
    init_body = {
        "post_info": {
            "title": title[:150],
            "privacy_level": os.environ.get("TIKTOK_PRIVACY_LEVEL", "PUBLIC_TO_EVERYONE"),
        },
        "source_info": {
            "source": "FILE_UPLOAD",
            "video_size": size,
            "chunk_size": size,
            "total_chunk_count": 1,
        },
    }
    init_req = urllib.request.Request(
        "https://open.tiktokapis.com/v2/post/publish/video/init/",
        data=json.dumps(init_body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8")).get("data", {})
        upload_url = data.get("upload_url", "")
        publish_id = data.get("publish_id", "")

    video_bytes = video_path.read_bytes()
    put_req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        headers={
            "Content-Type": "video/mp4",
            "Content-Range": f"bytes 0-{size - 1}/{size}",
            "Content-Length": str(size),
        },
        method="PUT",
    )
    with urllib.request.urlopen(put_req, timeout=180):
        print(f"[tiktok:{lang}] Uploaded publish_id={publish_id}")
        return {"platform": "tiktok", "lang": lang, "publish_id": publish_id}


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish episode videos to YouTube Shorts and TikTok.")
    parser.add_argument("episode_dir", type=Path)
    parser.add_argument("--privacy", default=os.environ.get("YOUTUBE_PRIVACY_STATUS", "public"))
    args = parser.parse_args()

    meta_path = args.episode_dir / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    results = []
    for lang in ("en", "ar"):
        video_path = args.episode_dir / f"video_{lang}.mp4"
        if not video_path.exists():
            continue
        title = meta.get(f"episode_title_{lang}", f"Daily Short ({lang}) #Shorts")
        desc = meta.get(f"description_{lang}", "")

        yt = upload_youtube_short(video_path, title, desc, lang, privacy_status=args.privacy)
        if yt:
            results.append(yt)
        tt = upload_tiktok_short(video_path, f"{title}\n{desc}", lang)
        if tt:
            results.append(tt)

    report_path = args.episode_dir / "publish_report.json"
    report_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
