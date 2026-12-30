#!/usr/bin/env python3
"""Stop 8-min workers, upload 3-min shot list, restart Veo (18 clips)."""
import subprocess
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
ROOT = Path(__file__).resolve().parent
ZONE = "us-central1-a"
PROJECT = "gen-lang-client-0840469163"
NAMES = [f"veo-skills-{i}" for i in range(1, 5)]


def main() -> int:
    subprocess.call(
        [GCLOUD, "compute", "instances", "delete", *NAMES, f"--zone={ZONE}", f"--project={PROJECT}", "--quiet"],
    )
    print("DELETED old veo-skills-1..4 (if existed)")
    return subprocess.call(["python", str(ROOT / "launch_agent_skills_tutorial.py"), "veo"])


if __name__ == "__main__":
    raise SystemExit(main())