#!/usr/bin/env python3
"""Poll Ep03 raws; voice, combine, Drive 1080p when ready (one job at a time)."""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03"


def count_raw() -> int:
    proc = subprocess.run([GSUTIL, "ls", f"{BUCKET}/raw/**/sample_0.mp4"], capture_output=True, text=True, check=False)
    out = (proc.stdout or "") + (proc.stderr or "")
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def count_voiced() -> int:
    proc = subprocess.run(
        [GSUTIL, "ls", f"{BUCKET}/final/**/AI_Unlocked_ep03_scene*_16x9.mp4"],
        capture_output=True,
        text=True,
        check=False,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def stat(path: str) -> bool:
    try:
        subprocess.run([GSUTIL, "stat", path], check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False


def run(script: str, *args: str) -> None:
    subprocess.run([sys.executable, str(ROOT / script), *args], check=False)


def main() -> int:
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    for tick in range(1, 500):
        r, v = count_raw(), count_voiced()
        print(f"tick {tick} raw={r} voiced={v}", flush=True)
        full_1080 = f"{BUCKET}/final/AI_Unlocked_EP03_Full_3min_16x9.mp4"
        if r >= 24 and v < 24:
            run("make_ai_unlocked_ep03_voice.py")
            v = count_voiced()
        if v >= 24 and not stat(full_1080):
            run("combine_ai_unlocked_ep03_longform.py")
        if stat(full_1080):
            code = subprocess.call([sys.executable, str(ROOT / "upload_longform_drive.py")])
            if code == 0:
                print("EP03_PIPELINE_DONE", flush=True)
                return 0
        time.sleep(interval)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())