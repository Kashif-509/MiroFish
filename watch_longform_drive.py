#!/usr/bin/env python3
"""Poll GCS; run combine / 4K / Drive only (no voice mux)."""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
EP1 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01"
EP2 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02"


def gs_stat(uri: str) -> bool:
    try:
        subprocess.run([GSUTIL, "stat", uri], check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False


def count_voiced(prefix: str, tag: str) -> int:
    try:
        out = subprocess.check_output(
            [GSUTIL, "ls", f"{prefix}/final/**/AI_Unlocked_{tag}_scene*_16x9.mp4"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        return 0
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def count_raw(prefix: str) -> int:
    try:
        out = subprocess.check_output([GSUTIL, "ls", f"{prefix}/raw/**/sample_0.mp4"], text=True, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return 0
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def run(script: str, *args: str) -> None:
    p = ROOT / script
    if p.exists():
        subprocess.run([sys.executable, str(p), *args], check=False)


def main() -> int:
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    for tick in range(1, 240):
        r1, v1 = count_raw(EP1), count_voiced(EP1, "EP01")
        r2, v2 = count_raw(EP2), count_voiced(EP2, "EP02")
        print(f"tick {tick} ep1 raw={r1} voiced={v1} ep2 raw={r2} voiced={v2}", flush=True)
        if v1 >= 24 and not gs_stat(f"{EP1}/final/AI_Unlocked_EP01_Full_3min_16x9.mp4"):
            run("combine_ai_unlocked_ep01_longform.py")
        if v2 >= 24 and not gs_stat(f"{EP2}/final/AI_Unlocked_EP02_Full_3min_16x9.mp4"):
            run("combine_ai_unlocked_ep02_longform.py")
        if gs_stat(f"{EP1}/final/AI_Unlocked_EP01_Full_3min_16x9.mp4") and not gs_stat(
            f"{EP1}/final/AI_Unlocked_EP01_Full_3min_4K_UHD.mp4"
        ):
            run("upscale_longform_4k.py", "01")
        if gs_stat(f"{EP2}/final/AI_Unlocked_EP02_Full_3min_16x9.mp4") and not gs_stat(
            f"{EP2}/final/AI_Unlocked_EP02_Full_3min_4K_UHD.mp4"
        ):
            run("upscale_longform_4k.py", "02")
        e1 = gs_stat(f"{EP1}/final/AI_Unlocked_EP01_Full_3min_4K_UHD.mp4")
        e2 = gs_stat(f"{EP2}/final/AI_Unlocked_EP02_Full_3min_4K_UHD.mp4")
        if e1 and e2:
            code = subprocess.call([sys.executable, str(ROOT / "upload_longform_4k_drive.py")])
            if code == 0:
                print("WATCH_COMPLETE", flush=True)
                return 0
        if r2 >= 24 and v2 < 24:
            run("make_ai_unlocked_ep02_voice.py")
        time.sleep(interval)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())