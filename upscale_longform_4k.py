#!/usr/bin/env python3
"""Upscale 1080p long-form masters to 4K UHD and upload to GCS."""
import subprocess
import sys
from pathlib import Path

GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
ROOT = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_4k")

EPISODES = [
    (
        "01",
        "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01",
        "AI_Unlocked_EP01_Full_3min_16x9.mp4",
        "AI_Unlocked_EP01_Full_3min_4K_UHD.mp4",
    ),
    (
        "02",
        "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02",
        "AI_Unlocked_EP02_Full_3min_16x9.mp4",
        "AI_Unlocked_EP02_Full_3min_4K_UHD.mp4",
    ),
    (
        "03",
        "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03",
        "AI_Unlocked_EP03_Full_3min_16x9.mp4",
        "AI_Unlocked_EP03_Full_3min_4K_UHD.mp4",
    ),
]


def upscale(src: Path, dst: Path) -> None:
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(src),
            "-vf", "scale=3840:2160:flags=lanczos,fps=30",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
            str(dst),
        ],
        check=True,
    )


def main() -> int:
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else {"01", "02"}
    ROOT.mkdir(parents=True, exist_ok=True)
    for ep, prefix, src_name, out_name in EPISODES:
        if ep not in only:
            continue
        src_uri = f"{prefix}/final/{src_name}"
        try:
            subprocess.run([GSUTIL, "stat", src_uri], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print("SKIP ep", ep, "no 1080p master")
            continue
        local_in = ROOT / src_name
        if not local_in.exists():
            subprocess.run([GSUTIL, "cp", src_uri, str(local_in)], check=True)
        local_out = ROOT / out_name
        print("UPSCALE", ep)
        upscale(local_in, local_out)
        subprocess.run([GSUTIL, "cp", str(local_out), f"{prefix}/final/{out_name}"], check=True)
        print("4K_UPLOADED", f"{prefix}/final/{out_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())