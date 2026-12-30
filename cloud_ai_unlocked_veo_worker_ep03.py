#!/usr/bin/env python3
"""Vertex Veo worker for AI Unlocked Ep03."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai_unlocked_ep03_scenes import MASTER, SCENE_BY_ID

PROJECT = "gen-lang-client-0840469163"
LOCATION = "us-central1"
MODEL = "veo-3.1-generate-001"
FALLBACK_MODEL = "veo-3.1-fast-generate-001"
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03"
GCLOUD = os.environ.get("GCLOUD", "gcloud")
ACTIVE_MODEL = MODEL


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


def submit(scene: dict, tok: str) -> str:
    global ACTIVE_MODEL
    params = {
        "aspectRatio": "16:9",
        "durationSeconds": 8,
        "sampleCount": 1,
        "personGeneration": "allow_adult",
        "generateAudio": False,
        "storageUri": f"{BUCKET}/raw/scene{scene['id']}/",
        "resolution": "1080p",
    }
    body = {"instances": [{"prompt": MASTER + " " + scene["prompt"]}], "parameters": params}
    models = [MODEL, FALLBACK_MODEL]
    last_exc: Exception | None = None
    for model in models:
        for attempt in ("1080p", "default"):
            p = dict(params)
            if attempt == "default":
                p.pop("resolution", None)
            try:
                data = post(f"{base_url(model)}:predictLongRunning", {"instances": body["instances"], "parameters": p}, tok)
                ACTIVE_MODEL = model
                log(f"scene{scene['id']} model={model} res={attempt}")
                return data["name"]
            except Exception as exc:
                last_exc = exc
                log(f"scene{scene['id']} try {model}/{attempt} {exc}")
    raise last_exc or RuntimeError("submit failed")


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


def upload_local(path: Path, dest: str) -> None:
    subprocess.run([GCLOUD, "storage", "cp", str(path), dest], check=True)


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: cloud_ai_unlocked_veo_worker_ep03.py SCENE_IDS WORKER_NAME", file=sys.stderr)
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
            log(f"scene{sid} submitted {item['op'].split('/')[-1]}")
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
            log("waiting " + ",".join(k for k, v in pending.items() if not v.get("uri")))
            time.sleep(30)

    out = Path(f"/tmp/{wname}_DONE.txt")
    out.write_text(
        "\n".join(f"{sid}\t{pending[sid].get('uri', 'FAIL')}" for sid in sorted(pending)) + "\n",
        encoding="utf-8",
    )
    upload_local(out, f"{BUCKET}/status/{wname}_DONE.txt")
    log(f"{wname} ALL_SCENES_DONE model={ACTIVE_MODEL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())