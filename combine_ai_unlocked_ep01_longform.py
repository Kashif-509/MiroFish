#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01"
ROOT = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_ep01_longform")
OUT = "AI_Unlocked_EP01_Full_3min_16x9.mp4"


def main() -> int:
    ROOT.mkdir(parents=True, exist_ok=True)
    parts: list[Path] = []
    for sid in range(1, 25):
        key = f"{sid:02d}"
        uri = f"{BUCKET}/final/scene{key}/AI_Unlocked_EP01_scene{key}_16x9.mp4"
        local = ROOT / f"s{key}.mp4"
        try:
            subprocess.run([GSUTIL, "stat", uri], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print("MISSING", key)
            return 2
        if not local.exists():
            subprocess.run([GSUTIL, "cp", uri, str(local)], check=True)
        parts.append(local)
    lst = ROOT / "concat.txt"
    lst.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in parts) + "\n", encoding="utf-8")
    out = ROOT / OUT
    subprocess.run(
        [
            FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
            "-vf", "scale=1920:1080:flags=lanczos,fps=30",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out),
        ],
        check=True,
    )
    subprocess.run([GSUTIL, "cp", str(out), f"{BUCKET}/final/{OUT}"], check=True)
    print("UPLOADED", f"{BUCKET}/final/{OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())