#!/usr/bin/env python3
"""Generate 3x 4K YouTube thumbnails per AIGeeks video via Vertex gemini-2.5-flash-image."""
from __future__ import annotations

import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
PROJECT = "gen-lang-client-0840469163"
MODEL = "gemini-2.5-flash-image"
BUCKET = "gs://ai-agents-5hr-707337266946/aigeeks_thumbnails_4k"
OUT = ROOT / "aigeeks_thumbnails_work"
CATALOG = ROOT / "aigeeks_youtube_catalog.json"
W, H = 3840, 2160
YT_W, YT_H = 1280, 720

VARIANTS = (
    (
        "A_cinematic",
        "Cinematic YouTube thumbnail 16:9, dramatic lighting, bold focal metaphor, high contrast, "
        "tech education channel AIGeeks, topic: {hook}. No logos, no watermark, no paragraph text, "
        "no more than four large English words if any text.",
    ),
    (
        "B_ui_diagram",
        "Clean dark software UI YouTube thumbnail 16:9, minimal diagram or code editor aesthetic, "
        "neon accent lines, topic: {hook}. AIGeeks Python hands-on style. Sharp, readable composition, "
        "no logos, no watermark, avoid tiny unreadable text.",
    ),
    (
        "C_before_after",
        "Split YouTube thumbnail 16:9 showing before-vs-after contrast, one side wrong one side right, "
        "topic: {hook}. High saturation, click-worthy, AIGeeks tech tutorial. No logos, no watermark, "
        "max four bold English words.",
    ),
)

API = (
    f"https://us-central1-aiplatform.googleapis.com/v1/projects/{PROJECT}"
    f"/locations/us-central1/publishers/google/models/{MODEL}:generateContent"
)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def token() -> str:
    return subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()


def generate_png(prompt: str, tok: str, retries: int = 12) -> bytes:
    body = json.dumps(
        {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {"aspectRatio": "16:9"},
            },
        }
    ).encode()
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(
            API,
            data=body,
            headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                data = json.loads(r.read())
            for p in data.get("candidates", [{}])[0].get("content", {}).get("parts", []):
                if "inlineData" in p:
                    return base64.b64decode(p["inlineData"]["data"])
            raise RuntimeError("no image in response: " + json.dumps(data)[:400])
        except (urllib.error.HTTPError, TimeoutError, RuntimeError) as e:
            last_err = e
            if isinstance(e, urllib.error.HTTPError) and e.code == 429:
                wait = min(180, 20 * (2**attempt))
            else:
                wait = 10 + attempt * 8
            log(f"RETRY {attempt + 1}/{retries} {e} sleep {wait}s")
            time.sleep(wait)
            tok = token()
    raise last_err or RuntimeError("generate failed")


def upscale_and_exports(src: Path, base: Path) -> None:
    png4k = base.with_name(base.stem + "_4K.png")
    jpg_yt = base.with_name(base.stem + "_YouTube_1280.jpg")
    subprocess.check_call(
        [
            FFMPEG,
            "-y",
            "-i",
            str(src),
            "-vf",
            f"scale={W}:{H}:flags=lanczos",
            "-pix_fmt",
            "rgb24",
            str(png4k),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.check_call(
        [
            FFMPEG,
            "-y",
            "-i",
            str(png4k),
            "-vf",
            f"scale={YT_W}:{YT_H}:flags=lanczos",
            "-q:v",
            "3",
            str(jpg_yt),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    src.unlink(missing_ok=True)


def gcs_upload(local: Path, dest: str) -> None:
    subprocess.check_call([GSUTIL, "-q", "cp", str(local), dest])


def main() -> int:
    videos = json.loads(CATALOG.read_text(encoding="utf-8"))
    only = sys.argv[1:] if len(sys.argv) > 1 else []
    OUT.mkdir(parents=True, exist_ok=True)
    tok = token()
    done = 0
    failed: list[str] = []
    for v in videos:
        if only and v["id"] not in only and v["slug"] not in only:
            continue
        folder = OUT / f"{v['id']}_{v['slug']}"
        folder.mkdir(parents=True, exist_ok=True)
        meta_path = folder / "video.json"
        meta_path.write_text(
            json.dumps({"title": v["title"], "hook": v["hook"]}, indent=2),
            encoding="utf-8",
        )
        for vname, tmpl in VARIANTS:
            final_png = folder / f"thumb_{vname}_4K.png"
            if final_png.is_file() and final_png.stat().st_size > 50_000:
                log(f"SKIP {v['id']} {vname} (exists)")
                continue
            prompt = (
                "Generate ONLY one image. "
                + tmpl.format(hook=v["hook"], title=v["title"])
            )
            log(f"GEN {v['id']} {vname} …")
            try:
                raw = folder / f"thumb_{vname}_raw.png"
                raw.write_bytes(generate_png(prompt, tok))
                base = folder / f"thumb_{vname}"
                upscale_and_exports(raw, base)
                tok = token()
                gcs_upload(final_png, f"{BUCKET}/{v['id']}_{v['slug']}/{final_png.name}")
                done += 1
            except Exception as exc:
                failed.append(f"{v['id']} {vname}: {exc}")
                log(f"FAIL {v['id']} {vname} {exc}")
            time.sleep(12)
    log(f"DONE new_or_regen={done} failed={len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())