#!/usr/bin/env python3
"""Upload Ep03 code and start 4 parallel GCE Veo workers."""
import subprocess
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
PROJECT = "gen-lang-client-0840469163"
ZONE = "us-central1-a"
PREFIX = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03/code"
ROOT = Path(__file__).resolve().parent

WORKERS = [
    ("veo-ep03-1", "01|02|03|04|05|06"),
    ("veo-ep03-2", "07|08|09|10|11|12"),
    ("veo-ep03-3", "13|14|15|16|17|18"),
    ("veo-ep03-4", "19|20|21|22|23|24"),
]
CODE_FILES = (
    "ai_unlocked_ep03_scenes.py",
    "cloud_ai_unlocked_veo_worker_ep03.py",
    "startup_veo_unlock_ep03.sh",
)


def run(args: list[str], check: bool = True) -> None:
    print("+", " ".join(args), flush=True)
    subprocess.run(args, check=check)


def upload_code() -> None:
    for name in CODE_FILES:
        run([GSUTIL, "cp", str(ROOT / name), f"{PREFIX}/{name}"])


def create_worker(name: str, scenes: str) -> None:
    startup = ROOT / "startup_veo_unlock_ep03.sh"
    scenes_file = ROOT / f"_meta_{name}_scenes.txt"
    name_file = ROOT / f"_meta_{name}_worker.txt"
    scenes_file.write_text(scenes, encoding="ascii")
    name_file.write_text(name, encoding="ascii")
    run(
        [
            GCLOUD,
            "compute",
            "instances",
            "delete",
            name,
            f"--project={PROJECT}",
            f"--zone={ZONE}",
            "--quiet",
        ],
        check=False,
    )
    run(
        [
            GCLOUD,
            "compute",
            "instances",
            "create",
            name,
            f"--project={PROJECT}",
            f"--zone={ZONE}",
            "--machine-type=e2-standard-4",
            "--boot-disk-size=30GB",
            "--boot-disk-type=pd-balanced",
            "--scopes=cloud-platform",
            "--image-family=debian-12",
            "--image-project=debian-cloud",
            f"--metadata-from-file=startup-script={startup},SCENE_IDS={scenes_file},WORKER_NAME={name_file}",
        ],
        check=False,
    )


def main() -> int:
    upload_code()
    for name, scenes in WORKERS:
        create_worker(name, scenes)
    print("CONSOLE", f"https://console.cloud.google.com/compute/instances?project={PROJECT}")
    print("OUTPUT", "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03/raw/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())