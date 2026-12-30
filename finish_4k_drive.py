#!/usr/bin/env python3
"""After Ep01 longform in GCS: combine Ep02, 4K both, upload Drive."""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
EP1 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01/final/AI_Unlocked_EP01_Full_3min_16x9.mp4"
EP2 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02/final/AI_Unlocked_EP02_Full_3min_16x9.mp4"


def stat(uri: str) -> bool:
    try:
        subprocess.run([GSUTIL, "stat", uri], check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False


def run(script: str, *args: str) -> int:
    return subprocess.call([sys.executable, str(ROOT / script), *args])


def main() -> int:
    for _ in range(360):
        if stat(EP1):
            print("EP01 longform ready", flush=True)
            break
        time.sleep(30)
    else:
        return 1
    if not stat(EP2):
        run("combine_ai_unlocked_ep02_longform.py")
    if not stat(f"{EP1.replace('_16x9.mp4', '_4K_UHD.mp4')}"):
        run("upscale_longform_4k.py", "01")
    if not stat(f"{EP2.replace('_16x9.mp4', '_4K_UHD.mp4')}"):
        run("upscale_longform_4k.py", "02")
    return run("upload_longform_4k_drive.py")


if __name__ == "__main__":
    raise SystemExit(main())