#!/usr/bin/env python3
"""Upload 1080p long-form masters to Google Drive."""
import json
import sys
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
LOCAL = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_drive")
FOLDER = "AI Unlocked Long Form 4K"
CHUNK = 8 * 1024 * 1024

FILES = [
    (
        "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01/final/AI_Unlocked_EP01_Full_3min_16x9.mp4",
        "AI_Unlocked_EP01_Inside_the_AI_Brain_1080p.mp4",
    ),
    (
        "gs://ai-agents-5hr-707337266946/ai_unlocked_ep02/final/AI_Unlocked_EP02_Full_3min_16x9.mp4",
        "AI_Unlocked_EP02_Build_Your_First_AI_App_1080p.mp4",
    ),
    (
        "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03/final/AI_Unlocked_EP03_Full_3min_16x9.mp4",
        "AI_Unlocked_EP03_The_Art_of_Prompt_Engineering_1080p.mp4",
    ),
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
    st, body = drive_json(
        "GET",
        "https://www.googleapis.com/drive/v3/files?q=" + urllib.request.quote(q) + "&fields=files(id)",
        tok,
    )
    files = json.loads(body).get("files", [])
    if files:
        return files[0]["id"]
    meta = json.dumps({"name": FOLDER, "mimeType": "application/vnd.google-apps.folder"}).encode()
    st, body = drive_json(
        "POST",
        "https://www.googleapis.com/drive/v3/files?fields=id",
        tok,
        meta,
        {"Content-Type": "application/json"},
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
            clen = len(chunk)
            put = urllib.request.Request(
                session,
                data=chunk,
                headers={"Content-Length": str(clen), "Content-Range": f"bytes {offset}-{end}/{size}"},
                method="PUT",
            )
            try:
                with urllib.request.urlopen(put, timeout=600) as r:
                    if r.status in (200, 201):
                        info = json.loads(r.read().decode())
                        print("UPLOADED", name, info.get("webViewLink", ""))
                        return
            except urllib.error.HTTPError as e:
                if e.code in (308, 503):
                    offset = end + 1
                    continue
                raise
            offset = end + 1
    print("UPLOADED", name)


def gs_exists(uri: str) -> bool:
    return subprocess.run([GSUTIL, "stat", uri], capture_output=True).returncode == 0


def pick_files(argv: list[str]) -> list[tuple[str, str]]:
    if not argv:
        return FILES
    want = {a.zfill(2) for a in argv}
    out = [f for f in FILES if any(f"EP{ep}_" in f[1] for ep in want)]
    return out or FILES


def main() -> int:
    tok = token()
    fid = folder_id(tok)
    LOCAL.mkdir(parents=True, exist_ok=True)
    uploaded = 0
    for uri, name in pick_files(sys.argv[1:]):
        if not gs_exists(uri):
            print("SKIP (not on GCS yet)", name)
            continue
        local = LOCAL / name
        if not local.exists() or local.stat().st_size < 1000:
            subprocess.run([GSUTIL, "cp", uri, str(local)], check=True)
        resumable_upload(local, name, fid, tok)
        uploaded += 1
    st, body = drive_json("GET", f"https://www.googleapis.com/drive/v3/files/{fid}?fields=webViewLink", tok)
    print("FOLDER", json.loads(body).get("webViewLink", ""))
    print("COUNT", uploaded)
    return 0 if uploaded else 2


if __name__ == "__main__":
    raise SystemExit(main())