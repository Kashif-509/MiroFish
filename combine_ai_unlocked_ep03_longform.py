#!/usr/bin/env python3
"""Concatenate 24 voiced ep03 scenes into one 3-minute 16:9 master."""
import subprocess
import sys
import time
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03"
ROOT = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_ep03_longform")
OUT_NAME = "AI_Unlocked_EP03_Full_3min_16x9.mp4"


def gs_list(pattern: str) -> list[str]:
    try:
        out = subprocess.check_output([GSUTIL, "ls", pattern], text=True)
    except subprocess.CalledProcessError:
        return []
    return [ln.strip() for ln in out.splitlines() if ln.strip().startswith("gs://")]


def sync_scenes() -> list[Path]:
    ROOT.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    missing: list[str] = []
    for sid in range(1, 25):
        key = f"{sid:02d}"
        uri = f"{BUCKET}/final/scene{key}/AI_Unlocked_ep03_scene{key}_16x9.mp4"
        local = ROOT / f"scene{key}.mp4"
        try:
            subprocess.run([GSUTIL, "stat", uri], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            missing.append(key)
            continue
        if local.exists() and local.stat().st_size > 100_000:
            paths.append(local)
            continue
        part = local.with_suffix(".part.mp4")
        for attempt in range(1, 4):
            try:
                if part.exists():
                    part.unlink()
                subprocess.run([GSUTIL, "cp", uri, str(part)], check=True)
                if local.exists():
                    local.unlink()
                part.replace(local)
                break
            except (OSError, subprocess.CalledProcessError):
                if attempt == 3:
                    raise
                time.sleep(5)
        paths.append(local)
    if missing:
        print(f"MISSING voiced scenes: {','.join(missing)}")
        return []
    return paths


def concat(parts: list[Path]) -> Path:
    lst = ROOT / "concat.txt"
    lines = []
    for p in parts:
        safe = str(p.resolve()).replace("\\", "/").replace("'", "'\\''")
        lines.append(f"file '{safe}'")
    lst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out = ROOT / OUT_NAME
    subprocess.run(
        [
            FFMPEG,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(lst),
            "-vf",
            "scale=1920:1080:flags=lanczos,fps=30",
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(out),
        ],
        check=True,
    )
    return out


def upload_master(path: Path) -> None:
    subprocess.run([GSUTIL, "cp", str(path), f"{BUCKET}/final/{OUT_NAME}"], check=True)
    subprocess.run(
        [GSUTIL, "cp", str(path), f"{BUCKET}/final/4K_upscale_pending/{OUT_NAME}"],
        check=False,
    )


def main() -> int:
    parts = sync_scenes()
    if len(parts) != 24:
        print(f"NEED_24 got={len(parts)}")
        return 2
    master = concat(parts)
    upload_master(master)
    print("LONGFORM_UPLOADED", f"{BUCKET}/final/{OUT_NAME}")
    import sys
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
