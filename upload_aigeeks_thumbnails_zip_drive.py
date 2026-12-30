#!/usr/bin/env python3
"""Upload thumbnail zip to Google Drive folder AIGeeks Thumbnails 4K."""
import json
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
ROOT = Path(__file__).resolve().parent
FOLDER_NAME = "AIGeeks Thumbnails 4K"
CHUNK = 8 * 1024 * 1024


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
    q = f"mimeType='application/vnd.google-apps.folder' and name='{FOLDER_NAME}' and trashed=false"
    _, body = drive_json(
        "GET",
        "https://www.googleapis.com/drive/v3/files?q=" + urllib.parse.quote(q) + "&fields=files(id)",
        tok,
    )
    files = json.loads(body).get("files", [])
    if files:
        return files[0]["id"]
    meta = json.dumps({"name": FOLDER_NAME, "mimeType": "application/vnd.google-apps.folder"}).encode()
    _, body = drive_json(
        "POST",
        "https://www.googleapis.com/drive/v3/files?fields=id",
        tok,
        meta,
        {"Content-Type": "application/json"},
    )
    return json.loads(body)["id"]


def resumable_upload(path: Path, parent: str, tok: str) -> str:
    meta = json.dumps({"name": path.name, "parents": [parent]}).encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&fields=id,webViewLink",
        data=meta,
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "application/zip",
            "X-Upload-Content-Length": str(path.stat().st_size),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        session = r.headers["Location"]
    size = path.stat().st_size
    sent = 0
    with path.open("rb") as f:
        while sent < size:
            chunk = f.read(CHUNK)
            end = min(sent + len(chunk), size) - 1
            req = urllib.request.Request(
                session,
                data=chunk,
                headers={
                    "Authorization": f"Bearer {tok}",
                    "Content-Length": str(len(chunk)),
                    "Content-Range": f"bytes {sent}-{end}/{size}",
                },
                method="PUT",
            )
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    if r.status in (200, 201):
                        body = json.loads(r.read())
                        return body.get("webViewLink", body.get("id", ""))
            except urllib.error.HTTPError as e:
                if e.code in (308, 404):
                    sent += len(chunk)
                    continue
                raise
            sent += len(chunk)
    raise RuntimeError("upload incomplete")


def main() -> int:
    zips = sorted(ROOT.glob("AIGeeks_YouTube_Thumbnails_4K_*.zip"), key=lambda p: p.stat().st_mtime)
    if not zips:
        print("NO_ZIP")
        return 1
    path = zips[-1] if len(sys.argv) < 2 else Path(sys.argv[1])
    tok = token()
    fid = folder_id(tok)
    link = resumable_upload(path, fid, tok)
    print("DRIVE_UPLOADED", path.name, link)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())