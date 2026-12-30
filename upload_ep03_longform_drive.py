#!/usr/bin/env python3
"""Upload Ep03 1080p (and 4K if present) long-form to Google Drive."""
import json
import subprocess
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
LOCAL = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_ep03_drive")
FOLDER = "AI Unlocked Long Form 4K"
CHUNK = 8 * 1024 * 1024
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03/final"

FILES = [
    (f"{BUCKET}/AI_Unlocked_EP03_Full_3min_16x9.mp4", "AI_Unlocked_EP03_The_Art_of_Prompt_Engineering_1080p.mp4"),
    (f"{BUCKET}/AI_Unlocked_EP03_Full_3min_4K_UHD.mp4", "AI_Unlocked_EP03_The_Art_of_Prompt_Engineering_4K.mp4"),
]


def token() -> str:
    return subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()


def drive_json(method: str, url: str, tok: str, data: bytes | None = None, headers: dict | None = None):
    hdrs = {"Authorization": f"Bearer {tok}"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.read()


def folder_id(tok: str) -> str:
    q = f"mimeType='application/vnd.google-apps.folder' and name='{FOLDER}' and trashed=false"
    st, body = drive_json("GET", "https://www.googleapis.com/drive/v3/files?q=" + urllib.request.quote(q) + "&fields=files(id)", tok)
    files = json.loads(body).get("files", [])
    if files:
        return files[0]["id"]
    meta = json.dumps({"name": FOLDER, "mimeType": "application/vnd.google-apps.folder"}).encode()
    st, body = drive_json(
        "POST", "https://www.googleapis.com/drive/v3/files?fields=id", tok, meta, {"Content-Type": "application/json"}
    )
    return json.loads(body)["id"]


def resumable_upload(path: Path, name: str, parent: str, tok: str) -> None:
    meta = json.dumps({"name": name, "parents": [parent]}).encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&fields=id,webViewLink",
        data=meta,
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
            "X-Upload-Content-Length": str(path.stat().st_size),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        session = r.headers["Location"]
    size = path.stat().st_size
    offset = 0
    with path.open("rb") as fh:
        while offset < size:
            chunk = fh.read(CHUNK)
            end = min(offset + len(chunk), size) - 1
            put = urllib.request.Request(
                session,
                data=chunk,
                headers={"Content-Length": str(len(chunk)), "Content-Range": f"bytes {offset}-{end}/{size}"},
                method="PUT",
            )
            with urllib.request.urlopen(put, timeout=600) as r:
                if r.status in (200, 201):
                    info = json.loads(r.read().decode())
                    print("UPLOADED", name, info.get("webViewLink", ""))
                    return
            offset = end + 1


def main() -> int:
    tok = token()
    fid = folder_id(tok)
    LOCAL.mkdir(parents=True, exist_ok=True)
    n = 0
    for uri, name in FILES:
        try:
            subprocess.run([GSUTIL, "stat", uri], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print("WAIT", name)
            continue
        local = LOCAL / name
        if not local.exists() or local.stat().st_size < 1000:
            subprocess.run([GSUTIL, "cp", uri, str(local)], check=True)
        resumable_upload(local, name, fid, tok)
        n += 1
    st, body = drive_json("GET", f"https://www.googleapis.com/drive/v3/files/{fid}?fields=webViewLink", tok)
    print("FOLDER", json.loads(body).get("webViewLink", ""))
    return 0 if n else 2


if __name__ == "__main__":
    raise SystemExit(main())