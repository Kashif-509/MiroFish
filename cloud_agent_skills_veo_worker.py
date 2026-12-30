#!/usr/bin/env python3
"""Vertex Veo worker — Agent Skills tutorial. Usage: cloud_agent_skills_veo_worker.py 01|02|03 veo-skills-1"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_skills_tutorial_shots import MASTER, SCENE_BY_ID

PROJECT = "gen-lang-client-0840469163"
LOCATION = "us-central1"
MODEL = "veo-3.1-generate-001"
FALLBACK = "veo-3.1-fast-generate-001"
BUCKET = "gs://ai-agents-5hr-707337266946/agent_skills_tutorial"
REF_BUCKET = f"{BUCKET}/refs"
GCLOUD = os.environ.get("GCLOUD", "gcloud")
ACTIVE_MODEL = MODEL
REF_MAP = {
    "kai": "kai.png",
    "aiko": "aiko.png",
    "agent": "agent_chan.png",
    "scroll": "skill_scroll.png",
    "toolbox": "toolbox.png",
    "library": "skill_library.png",
}


def base_url(model: str) -> str:
    return (
        f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT}"
        f"/locations/{LOCATION}/publishers/google/models/{model}"
    )


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def metadata_token() -> str | None:
    req = urllib.request.Request(
        "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token",
        headers={"Metadata-Flavor": "Google"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode())["access_token"]
    except Exception:
        return None


def local_token() -> str:
    win = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
    cmd = win if os.path.isfile(win) else GCLOUD
    return subprocess.check_output([cmd, "auth", "print-access-token"], text=True).strip()


def token() -> str:
    return metadata_token() or local_token()


def post(url: str, payload: dict, tok: str) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json",
            "x-goog-user-project": PROJECT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {e.read().decode('utf-8', 'replace')[:600]}") from None


def ref_images(keys: list[str]) -> list[dict]:
    imgs = []
    for k in keys[:3]:
        fname = REF_MAP.get(k)
        if not fname:
            continue
        imgs.append(
            {
                "gcsUri": f"{REF_BUCKET}/{fname}",
                "mimeType": "image/png",
                "referenceType": "STYLE",
            }
        )
    return imgs


def submit(scene: dict, tok: str) -> str:
    global ACTIVE_MODEL
    prompt = MASTER + scene["prompt"]
    inst: dict = {"prompt": prompt}
    refs = ref_images(scene.get("refs") or [])
    if refs:
        inst["referenceImages"] = refs
    params = {
        "aspectRatio": "16:9",
        "durationSeconds": 8,
        "sampleCount": 1,
        "personGeneration": "allow_adult",
        "generateAudio": True,
        "storageUri": f"{BUCKET}/raw/scene{scene['id']}/",
        "resolution": "1080p",
    }
    body = {"instances": [inst], "parameters": params}
    for model in (MODEL, FALLBACK):
        for res in ("1080p", "default"):
            p = dict(params)
            if res == "default":
                p.pop("resolution", None)
            pay = {"instances": [inst], "parameters": p}
            try:
                data = post(f"{base_url(model)}:predictLongRunning", pay, tok)
                ACTIVE_MODEL = model
                log(f"scene{scene['id']} model={model} refs={len(refs)}")
                return data["name"]
            except Exception as exc:
                if refs and "reference" in str(exc).lower():
                    inst = {"prompt": prompt}
                    continue
                log(f"scene{scene['id']} {model}/{res} {exc}")
    raise RuntimeError(f"submit failed scene {scene['id']}")


def poll(op: str, tok: str) -> dict | None:
    data = post(f"{base_url(ACTIVE_MODEL)}:fetchPredictOperation", {"operationName": op}, tok)
    if not data.get("done"):
        return None
    if data.get("error"):
        raise RuntimeError(json.dumps(data["error"])[:800])
    return data.get("response") or data


def video_uri(resp: dict) -> str:
    for v in (resp or {}).get("videos") or []:
        if v.get("gcsUri"):
            return v["gcsUri"]
    raise RuntimeError("no gcsUri")


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: cloud_agent_skills_veo_worker.py SCENE_IDS WORKER_NAME", file=sys.stderr)
        return 2
    raw = sys.argv[1].replace("|", ",")
    ids = [x.strip().zfill(2) for x in raw.split(",") if x.strip()]
    wname = sys.argv[2]
    pending: dict[str, dict] = {}
    for sid in ids:
        sc = SCENE_BY_ID.get(sid)
        if sc:
            pending[sid] = {"scene": sc, "op": None, "uri": None}

    tok = token()
    for sid, item in pending.items():
        try:
            item["op"] = submit(item["scene"], tok)
            log(f"scene{sid} submitted")
            time.sleep(7)
        except Exception as exc:
            log(f"scene{sid} submit fail {exc}")

    while any(not v.get("uri") and v.get("op") for v in pending.values()):
        tok = token()
        for sid, item in pending.items():
            if item.get("uri") or not item.get("op"):
                continue
            try:
                resp = poll(item["op"], tok)
            except Exception as exc:
                log(f"scene{sid} poll {exc}")
                continue
            if resp is None:
                continue
            item["uri"] = video_uri(resp)
            log(f"scene{sid} DONE {item['uri']}")
        if any(not v.get("uri") for v in pending.values()):
            time.sleep(30)

    out = Path(f"/tmp/{wname}_DONE.txt")
    out.write_text(
        "\n".join(f"{sid}\t{pending[sid].get('uri', 'FAIL')}" for sid in sorted(pending)) + "\n",
        encoding="utf-8",
    )
    subprocess.run([GCLOUD, "storage", "cp", str(out), f"{BUCKET}/status/{wname}_DONE.txt"], check=True)
    log(f"{wname} ALL_SCENES_DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())