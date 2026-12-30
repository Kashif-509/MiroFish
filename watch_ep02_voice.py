#!/usr/bin/env python3
"""Re-run Ep02 voice mux until all 24 scene finals exist."""
import subprocess
import time
from pathlib import Path

GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
MAKE = Path(r"D:\Projects\AI\gogole cloud\make_ai_unlocked_ep02_voice.py")
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02"


def count_raw() -> int:
    out = subprocess.check_output([GSUTIL, "ls", f"{BUCKET}/raw/**/sample_0.mp4"], text=True)
    return len([ln for ln in out.splitlines() if ln.strip().startswith("gs://")])


def count_final() -> int:
    try:
        out = subprocess.check_output([GSUTIL, "ls", f"{BUCKET}/final/**/AI_Unlocked_EP02_scene*_16x9.mp4"], text=True)
    except subprocess.CalledProcessError:
        return 0
    return len([ln for ln in out.splitlines() if ln.strip().startswith("gs://")])


def main() -> int:
    for i in range(1, 41):
        raw = count_raw()
        final = count_final()
        print(f"tick {i} raw={raw} final_with_voice={final}")
        if raw >= 24 and final >= 24:
            print("ALL_24_VOICE_DONE")
            return 0
        if raw > final:
            subprocess.run(["python", str(MAKE)], check=False)
        time.sleep(240)
    print("TIMEOUT")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())