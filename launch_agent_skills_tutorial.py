#!/usr/bin/env python3
"""Upload tutorial code to GCS and start GCE workers (refs first, then Veo). All on Google Cloud."""
import argparse
import subprocess
import sys
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
PROJECT = "gen-lang-client-0840469163"
ZONE = "us-central1-a"
PREFIX = "gs://ai-agents-5hr-707337266946/agent_skills_tutorial/code"
ROOT = Path(__file__).resolve().parent

CODE_FILES = (
    "agent_skills_tutorial_shots.py",
    "cloud_agent_skills_veo_worker.py",
    "cloud_agent_skills_refs_worker.py",
    "startup_agent_skills_refs.sh",
    "startup_agent_skills_veo.sh",
    "agent_skills_narration_script.txt",
)

VEO_WORKERS = [
    ("veo-skills-1", "01|02|03|04|05|06"),
    ("veo-skills-2", "07|08|09|10|11|12"),
    ("veo-skills-3", "13|14|15|16|17|18"),
]


def run(args: list[str], check: bool = True) -> int:
    print("+", " ".join(args), flush=True)
    return subprocess.call(args) if not check else subprocess.run(args, check=check).returncode


def upload_code() -> None:
    for name in CODE_FILES:
        run([GSUTIL, "cp", str(ROOT / name), f"{PREFIX}/{name}"])


def create_instance(name: str, startup: Path, extra_meta: dict | None = None) -> None:
    cmd = [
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
        f"--metadata-from-file=startup-script={startup}",
    ]
    if extra_meta:
        for k, v in extra_meta.items():
            p = ROOT / f"_meta_{name}_{k}.txt"
            p.write_text(v, encoding="ascii")
            cmd.append(f"--metadata-from-file={k}={p}")
    run(cmd, check=False)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("upload", "refs", "veo", "all"), nargs="?", default="all")
    args = ap.parse_args()
    if args.phase in ("upload", "all"):
        upload_code()
        print("CODE", PREFIX)
    if args.phase in ("refs", "all"):
        if args.phase == "all":
            upload_code()
        create_instance("veo-skills-refs", ROOT / "startup_agent_skills_refs.sh")
        print("REFS_VM veo-skills-refs → gs://ai-agents-5hr-707337266946/agent_skills_tutorial/refs/")
    if args.phase == "veo":
        upload_code()
        for name, scenes in VEO_WORKERS:
            create_instance(
                name,
                ROOT / "startup_agent_skills_veo.sh",
                {"SCENE_IDS": scenes, "WORKER_NAME": name},
            )
        print("OUTPUT", "gs://ai-agents-5hr-707337266946/agent_skills_tutorial/raw/")
    if args.phase == "all":
        print("\nAfter refs/READY appears (~15 min), run:")
        print(f'  python "{ROOT / "launch_agent_skills_tutorial.py"}" veo')
    print("CONSOLE", f"https://console.cloud.google.com/compute/instances?project={PROJECT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())