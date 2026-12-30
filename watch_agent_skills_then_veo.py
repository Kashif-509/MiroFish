#!/usr/bin/env python3
"""Poll GCS refs/READY then start 4 Veo GCE workers (cloud-only)."""
import subprocess
import time

GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
READY = "gs://ai-agents-5hr-707337266946/agent_skills_tutorial/refs/READY"
LAUNCH = __file__.replace("watch_agent_skills_then_veo.py", "launch_agent_skills_tutorial.py")


def main() -> int:
    for i in range(120):
        code = subprocess.call([GSUTIL, "-q", "stat", READY], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if code == 0:
            print("REFS_READY → starting Veo workers", flush=True)
            return subprocess.call(["python", LAUNCH, "veo"])
        print(f"wait refs {i+1}/120", flush=True)
        time.sleep(30)
    print("TIMEOUT waiting for refs")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())