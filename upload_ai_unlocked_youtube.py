#!/usr/bin/env python3
"""Upload an AI Unlocked long-form episode to YouTube (OAuth via AILMS secrets)."""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AILMS_SCRIPTS = Path(r"D:\Projects\AILMS-main\AILMS-main\pipeline\scripts")
DEFAULT_SECRETS = Path(r"D:\Projects\AILMS-main\AILMS-main\output\client_secrets.json")
DEFAULT_TOKEN = Path(r"D:\Projects\AILMS-main\AILMS-main\output\youtube_token.json")


def parse_metadata(path: Path) -> tuple[str, str, list[str]]:
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"^(TITLE|DESCRIPTION|TAGS)\s*$", text, flags=re.MULTILINE)
    data: dict[str, str] = {}
    i = 1
    while i + 1 < len(blocks):
        data[blocks[i].strip()] = blocks[i + 1].strip()
        i += 2
    title = data.get("TITLE", "").strip()
    description = data.get("DESCRIPTION", "").strip()
    tags = [t.strip() for t in data.get("TAGS", "").split(",") if t.strip()]
    if not title or not description:
        raise ValueError(f"Incomplete metadata: {path}")
    return title, description, tags


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--video", type=Path, required=True)
    p.add_argument("--metadata", type=Path, default=ROOT / "ai_unlocked_ep01_youtube_metadata.txt")
    p.add_argument("--privacy", default="public", choices=["public", "unlisted", "private"])
    p.add_argument("--thumbnail")
    args = p.parse_args()

    os.environ.setdefault("YOUTUBE_CLIENT_SECRETS", str(DEFAULT_SECRETS))
    os.environ.setdefault("YOUTUBE_TOKEN", str(DEFAULT_TOKEN))
    if not Path(os.environ["YOUTUBE_CLIENT_SECRETS"]).is_file():
        print("Missing client_secrets.json — set YOUTUBE_CLIENT_SECRETS", file=sys.stderr)
        return 2
    if not args.video.is_file():
        print(f"Video not found: {args.video}", file=sys.stderr)
        return 2

    title, description, tags = parse_metadata(args.metadata)
    sys.path.insert(0, str(AILMS_SCRIPTS))
    from upload_youtube_short import build, credentials, set_thumbnail, upload_video  # type: ignore

    youtube = build("youtube", "v3", credentials=credentials())
    channel = youtube.channels().list(part="id,snippet", mine=True).execute()["items"][0]
    ch_title = channel["snippet"]["title"]
    ch_id = channel["id"]
    print(f"Channel: {ch_title} ({ch_id})", flush=True)

    video_id = upload_video(
        youtube,
        args.video,
        title,
        description,
        tags,
        args.privacy,
        channel_id=ch_id,
        stage_only=False,
    )
    if args.thumbnail and Path(args.thumbnail).is_file():
        set_thumbnail(youtube, video_id, Path(args.thumbnail))
    print(f"DONE https://youtu.be/{video_id}")
    print(f"Studio: https://studio.youtube.com/video/{video_id}/edit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())