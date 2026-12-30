#!/usr/bin/env python3
"""Generate character/prop refs on GCE via gemini-2.5-flash-image → GCS (for Veo consistency)."""
import base64
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path

PROJECT = "gen-lang-client-0840469163"
BUCKET = "gs://ai-agents-5hr-707337266946/agent_skills_tutorial/refs"
MODEL = "gemini-2.5-flash-image"
API = (
    f"https://us-central1-aiplatform.googleapis.com/v1/projects/{PROJECT}"
    f"/locations/us-central1/publishers/google/models/{MODEL}:generateContent"
)
GCLOUD = os.environ.get("GCLOUD", "gcloud")

REFS = {
    "kai.png": "Character sheet front and three-quarter view: Kai 20-year-old messy black hair green hoodie round glasses, plain white background, full body, 2D anime cel shading, no text.",
    "aiko.png": "Character sheet Sensei Aiko late 20s long silver ponytail navy blazer holding tablet, plain background, 2D anime, no text.",
    "agent_chan.png": "Character sheet Agent-chan small white round floating robot cyan eyes antenna, plain background, 2D anime, no text.",
    "skill_scroll.png": "Prop reference glowing golden scroll skill scroll abstract symbols no readable text plain background anime style.",
    "toolbox.png": "Prop reference red toolbox slightly open glowing tools inside plain background anime style no text.",
    "skill_library.png": "Prop reference tall bookshelf of glowing scrolls small room library anime style no text.",
}


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def token() -> str:
    req = urllib.request.Request(
        "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token",
        headers={"Metadata-Flavor": "Google"},
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())["access_token"]


def gen_png(prompt: str, tok: str) -> bytes:
    body = json.dumps(
        {
            "contents": [{"role": "user", "parts": [{"text": "Generate ONLY one image. " + prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "1:1"}},
        }
    ).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as r:
        data = json.loads(r.read())
    for p in data["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            return base64.b64decode(p["inlineData"]["data"])
    raise RuntimeError("no image")


def main() -> int:
    tmp = Path("/tmp/agent_skills_refs")
    tmp.mkdir(parents=True, exist_ok=True)
    tok = token()
    for name, prompt in REFS.items():
        dest = f"{BUCKET}/{name}"
        gsutil = "gsutil" if os.environ.get("GCLOUD") == "gcloud" else r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
        if subprocess.call([gsutil, "-q", "stat", dest], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
            log(f"SKIP {name}")
            continue
        log(f"GEN {name}")
        path = tmp / name
        for attempt in range(5):
            try:
                path.write_bytes(gen_png(prompt, tok))
                break
            except Exception as exc:
                log(f"RETRY {name} {exc}")
                time.sleep(10 + attempt * 8)
                tok = token()
        subprocess.check_call([gsutil, "cp", str(path), dest])
        log(f"UPLOADED {dest}")
        time.sleep(5)
    done = tmp / "READY"
    done.write_text("ok\n", encoding="ascii")
    subprocess.check_call([gsutil, "cp", str(done), f"{BUCKET}/READY"])
    log("REFS_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())