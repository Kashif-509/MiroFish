#!/usr/bin/env python3
"""When Ep03 1080p master is on GCS: upload Drive + copy to D:\\aigrok."""
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
GCS = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03/final/AI_Unlocked_EP03_Full_3min_16x9.mp4"
OUT = Path(r"D:\aigrok\AI_Unlocked_EP03_The_Art_of_Prompt_Engineering_1080p.mp4")
LOCAL = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_drive\AI_Unlocked_EP03_The_Art_of_Prompt_Engineering_1080p.mp4")


def stat(uri: str) -> bool:
    return subprocess.run([GSUTIL, "stat", uri], capture_output=True).returncode == 0


def main() -> int:
    print("Waiting for Ep03 1080p master on GCS...", flush=True)
    for _ in range(240):
        if stat(GCS):
            break
        time.sleep(30)
    else:
        print("TIMEOUT Ep03 master", flush=True)
        return 1
    code = subprocess.call([sys.executable, str(ROOT / "upload_longform_drive.py"), "03"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    src = LOCAL if LOCAL.exists() and LOCAL.stat().st_size > 1_000_000 else None
    if not src:
        subprocess.run([GSUTIL, "cp", GCS, str(OUT)], check=True)
    else:
        shutil.copy2(src, OUT)
    print("AIGROK", OUT, flush=True)
    return 0 if code == 0 else code


if __name__ == "__main__":
    raise SystemExit(main())