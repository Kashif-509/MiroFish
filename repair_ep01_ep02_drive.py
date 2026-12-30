#!/usr/bin/env python3
"""Ep02 combine if needed, then 4K Ep01+Ep02, Drive upload (serial)."""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
E1 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01/final"
E2 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02/final"


def stat(uri: str) -> bool:
    return subprocess.run([GSUTIL, "stat", uri], capture_output=True, check=False).returncode == 0


def run(script: str, *args: str) -> int:
    return subprocess.call([sys.executable, str(ROOT / script), *args])


def wait_ep02_full() -> bool:
    uri = f"{E2}/AI_Unlocked_EP02_Full_3min_16x9.mp4"
    if not stat(uri):
        run("combine_ai_unlocked_ep02_longform.py")
    for _ in range(180):
        if stat(uri):
            return True
        time.sleep(60)
    return stat(uri)


def main() -> int:
    if not stat(f"{E1}/AI_Unlocked_EP01_Full_3min_16x9.mp4"):
        print("MISSING Ep01 1080p master")
        return 1
    wait_ep02_full()
    if not stat(f"{E2}/AI_Unlocked_EP02_Full_3min_16x9.mp4"):
        return 1
    if not stat(f"{E1}/AI_Unlocked_EP01_Full_3min_4K_UHD.mp4"):
        run("upscale_longform_4k.py", "01")
    if not stat(f"{E2}/AI_Unlocked_EP02_Full_3min_4K_UHD.mp4"):
        run("upscale_longform_4k.py", "02")
    return run("upload_longform_4k_drive.py")


if __name__ == "__main__":
    raise SystemExit(main())