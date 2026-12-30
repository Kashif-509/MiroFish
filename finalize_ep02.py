#!/usr/bin/env python3
"""When 24 Ep02 clips exist: voice mux, then one 3-minute long-form combine."""
import subprocess
import sys
import time
from pathlib import Path

GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
ROOT = Path(__file__).resolve().parent
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02"


def count_raw() -> int:
    try:
        out = subprocess.check_output([GSUTIL, "ls", f"{BUCKET}/raw/**/sample_0.mp4"], text=True)
    except subprocess.CalledProcessError:
        return 0
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def count_voiced() -> int:
    try:
        out = subprocess.check_output(
            [GSUTIL, "ls", f"{BUCKET}/final/**/AI_Unlocked_EP02_scene*_16x9.mp4"],
            text=True,
        )
    except subprocess.CalledProcessError:
        return 0
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def longform_exists() -> bool:
    try:
        subprocess.run(
            [GSUTIL, "stat", f"{BUCKET}/final/AI_Unlocked_EP02_Full_3min_16x9.mp4"],
            check=True,
            capture_output=True,
        )
        return True
    except subprocess.CalledProcessError:
        return False


def main() -> int:
    ticks = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    for i in range(1, ticks + 1):
        raw = count_raw()
        voiced = count_voiced()
        print(f"[{i}/{ticks}] raw={raw} voiced={voiced}")
        if raw >= 24 and voiced < 24:
            subprocess.run([sys.executable, str(ROOT / "make_ai_unlocked_ep02_voice.py")], check=False)
            voiced = count_voiced()
        if voiced >= 24 and not longform_exists():
            code = subprocess.call([sys.executable, str(ROOT / "combine_ai_unlocked_ep02_longform.py")])
            if code == 0:
                print("EP02_FINALIZE_DONE")
                return 0
        elif longform_exists():
            print("EP02_FINALIZE_DONE already")
            return 0
        time.sleep(240)
    print("EP02_FINALIZE_TIMEOUT")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())