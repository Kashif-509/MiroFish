#!/usr/bin/env python3
"""When Ep02 1080p is on GCS: upload Ep01–Ep02 1080p to Drive."""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
EP02 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02/final/AI_Unlocked_EP02_Full_3min_16x9.mp4"


def stat(uri: str) -> bool:
    return subprocess.run([GSUTIL, "stat", uri], capture_output=True).returncode == 0


def main() -> int:
    print("Waiting for Ep02 1080p master...", flush=True)
    for _ in range(360):
        if stat(EP02):
            print("Ep02 master found. Uploading 1080p long-forms...", flush=True)
            return subprocess.call([sys.executable, str(ROOT / "upload_longform_drive.py")])
        time.sleep(30)
    print("TIMEOUT waiting Ep02 master", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())