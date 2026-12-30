#!/usr/bin/env python3
"""Voice + combine + 4K + Drive for Ep01 and Ep02."""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"


def gs_stat(uri: str) -> bool:
    try:
        subprocess.run([GSUTIL, "stat", uri], check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False


def count_voiced(prefix: str, tag: str) -> int:
    try:
        out = subprocess.check_output([GSUTIL, "ls", f"{prefix}/final/**/AI_Unlocked_{tag}_scene*_16x9.mp4"], text=True)
    except subprocess.CalledProcessError:
        return 0
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def count_raw(prefix: str) -> int:
    try:
        out = subprocess.check_output([GSUTIL, "ls", f"{prefix}/raw/**/sample_0.mp4"], text=True)
    except subprocess.CalledProcessError:
        return 0
    return len([x for x in out.splitlines() if x.strip().startswith("gs://")])


def run(script: str, *args: str) -> None:
    p = ROOT / script
    if p.exists():
        subprocess.run([sys.executable, str(p), *args], check=False)


def main() -> int:
    ep1 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01"
    ep2 = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02"
    for tick in range(1, 121):
        r1, v1 = count_raw(ep1), count_voiced(ep1, "EP01")
        r2, v2 = count_raw(ep2), count_voiced(ep2, "EP02")
        print(f"tick {tick} ep1 raw={r1} voiced={v1} ep2 raw={r2} voiced={v2}")
        if v1 < 24 and r1 >= 24:
            run("make_ai_unlocked_ep01_voice.py")
        elif v1 < 24 and r1 < 24:
            run("make_ai_unlocked_ep01_voice.py")
        if v2 < 24:
            run("make_ai_unlocked_ep02_voice.py")
        if v1 >= 24 and not gs_stat(f"{ep1}/final/AI_Unlocked_EP01_Full_3min_16x9.mp4"):
            run("combine_ai_unlocked_ep01_longform.py")
        if v2 >= 24 and not gs_stat(f"{ep2}/final/AI_Unlocked_EP02_Full_3min_16x9.mp4"):
            run("combine_ai_unlocked_ep02_longform.py")
        if gs_stat(f"{ep1}/final/AI_Unlocked_EP01_Full_3min_16x9.mp4") and not gs_stat(
            f"{ep1}/final/AI_Unlocked_EP01_Full_3min_4K_UHD.mp4"
        ):
            run("upscale_longform_4k.py", "01")
        if gs_stat(f"{ep2}/final/AI_Unlocked_EP02_Full_3min_16x9.mp4") and not gs_stat(
            f"{ep2}/final/AI_Unlocked_EP02_Full_3min_4K_UHD.mp4"
        ):
            run("upscale_longform_4k.py", "02")
        e1_4k = gs_stat(f"{ep1}/final/AI_Unlocked_EP01_Full_3min_4K_UHD.mp4")
        e2_4k = gs_stat(f"{ep2}/final/AI_Unlocked_EP02_Full_3min_4K_UHD.mp4")
        if e1_4k and e2_4k:
            code = subprocess.call([sys.executable, str(ROOT / "upload_longform_4k_drive.py")])
            if code == 0:
                print("PIPELINE_COMPLETE")
                return 0
        if e1_4k and v2 < 24:
            subprocess.call([sys.executable, str(ROOT / "upload_longform_4k_drive.py")])
        time.sleep(300)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())