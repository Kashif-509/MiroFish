"""Download AI Unlocked Ep01 raw clips from GCS and upload to Google Drive."""
import json
import mimetypes
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
LOCAL = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_ep01_drive")
FOLDER_NAME = "AI Unlocked Ep01 - Raw Clips"
BUCKET_GLOB = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01/raw/scene*/**/sample_0.mp4"


def token() -> str:
    return subprocess.check_output(
        [GCLOUD, "auth", "print-access-token"], text=True
    ).strip()


def call(method: str, url: str, data: bytes | None = None, headers: dict | None = None):
    hdrs = {"Authorization": "Bearer " + token()}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def sync_from_gcs() -> list[Path]:
    LOCAL.mkdir(parents=True, exist_ok=True)
    listing = subprocess.check_output(
        [GSUTIL, "ls", "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01/raw/scene*/**/sample_0.mp4"],
        text=True,
    ).splitlines()
    paths: list[Path] = []
    for uri in listing:
        uri = uri.strip()
        if not uri.startswith("gs://"):
            continue
        parts = uri.split("/")
        scene = next((p for p in parts if p.startswith("scene") and p[5:].isdigit()), None)
        if not scene:
            continue
        sid = scene.replace("scene", "").zfill(2)
        dst = LOCAL / f"AI_Unlocked_scene{sid}_16x9.mp4"
        if not dst.exists() or dst.stat().st_size < 1000:
            subprocess.run([GSUTIL, "cp", uri, str(dst)], check=True)
        paths.append(dst)
    return sorted(paths)


def folder_id() -> str:
    q = (
        "mimeType='application/vnd.google-apps.folder' and "
        f"name='{FOLDER_NAME}' and trashed=false"
    )
    status, body = call(
        "GET",
        "https://www.googleapis.com/drive/v3/files?q="
        + urllib.request.quote(q)
        + "&fields=files(id,name,webViewLink)&spaces=drive",
    )
    if status != 200:
        raise RuntimeError(f"LIST_FAIL {status}")
    files = json.loads(body).get("files", [])
    if files:
        return files[0]["id"]
    meta = json.dumps(
        {"name": FOLDER_NAME, "mimeType": "application/vnd.google-apps.folder"}
    ).encode()
    status, body = call(
        "POST",
        "https://www.googleapis.com/drive/v3/files?fields=id,webViewLink",
        data=meta,
        headers={"Content-Type": "application/json"},
    )
    if status not in (200, 201):
        raise RuntimeError(f"FOLDER_FAIL {status} {body[:200]}")
    created = json.loads(body)
    print("FOLDER_CREATED", created.get("webViewLink", ""))
    return created["id"]


def upload_file(path: Path, parent: str) -> None:
    import time as _time

    mime = mimetypes.guess_type(path.name)[0] or "video/mp4"
    raw = path.read_bytes()
    boundary = "ai_unlocked_boundary"
    meta = json.dumps({"name": path.name, "parents": [parent]}).encode()
    body = b"".join(
        [
            f"--{boundary}\r\n".encode(),
            b"Content-Type: application/json; charset=UTF-8\r\n\r\n",
            meta,
            b"\r\n",
            f"--{boundary}\r\n".encode(),
            f"Content-Type: {mime}\r\n\r\n".encode(),
            raw,
            b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ]
    )
    last_err = ""
    for attempt in range(1, 6):
        status, resp = call(
            "POST",
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name,webViewLink",
            data=body,
            headers={"Content-Type": f"multipart/related; boundary={boundary}"},
        )
        if status in (200, 201):
            info = json.loads(resp)
            print("UPLOADED", info.get("name"), info.get("webViewLink", ""))
            return
        last_err = resp[:300].decode("utf-8", "replace")
        print(f"RETRY {attempt} {path.name} {status}")
        _time.sleep(15 * attempt)
    raise RuntimeError(f"UPLOAD_FAIL {path.name} {last_err}")


def main() -> int:
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    status, body = call(
        "GET", "https://www.googleapis.com/drive/v3/about?fields=user(emailAddress)"
    )
    if status != 200:
        print("DRIVE_AUTH_FAIL", status, body[:300].decode("utf-8", "replace"))
        return 2
    print("DRIVE_OK", json.loads(body)["user"]["emailAddress"])
    files = sync_from_gcs()
    if only:
        only_set = {x.strip().zfill(2) for x in only}
        files = [p for p in files if any(p.name.startswith(f"AI_Unlocked_scene{s}_") for s in only_set)]
    if len(files) < 24 and not only:
        print(f"WARN expected 24 files, got {len(files)}")
    fid = folder_id()
    for path in files:
        upload_file(path, fid)
    status, body = call(
        "GET", f"https://www.googleapis.com/drive/v3/files/{fid}?fields=webViewLink"
    )
    if status == 200:
        print("FOLDER_LINK", json.loads(body).get("webViewLink", ""))
    print("ALL_UPLOADED", len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())