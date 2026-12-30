"""Upload shorts_book finals to the signed-in user's Google Drive.

Uses the gcloud user token. Does not print the token.
"""
import json
import mimetypes
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
LOCAL = Path(r"D:\Projects\AI\gogole cloud\shorts_book_final")
FOLDER_NAME = "AI Agents and Applications Shorts"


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
        with urllib.request.urlopen(req, timeout=300) as resp:
            body = resp.read()
            return resp.status, body
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def main() -> int:
    status, body = call(
        "GET", "https://www.googleapis.com/drive/v3/about?fields=user(emailAddress)"
    )
    if status != 200:
        snippet = body[:400].decode("utf-8", "replace")
        print(f"DRIVE_AUTH_FAIL {status} {snippet}")
        return 2
    email = json.loads(body)["user"]["emailAddress"]
    print(f"DRIVE_OK {email}")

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
        print("LIST_FAIL", status, body[:300].decode("utf-8", "replace"))
        return 3
    files = json.loads(body).get("files", [])
    if files:
        folder_id = files[0]["id"]
        print("FOLDER", folder_id)
    else:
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
            print("FOLDER_FAIL", status, body[:400].decode("utf-8", "replace"))
            return 4
        created = json.loads(body)
        folder_id = created["id"]
        print("FOLDER_CREATED", folder_id, created.get("webViewLink", ""))

    uploads = sorted(LOCAL.glob("EP*_Short_9x16.mp4")) + sorted(
        LOCAL.glob("EP*_Short_9x16.srt")
    )
    if len(uploads) < 10:
        print(f"LOCAL_MISSING count={len(uploads)} dir={LOCAL}")
        return 5

    for path in uploads:
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        raw = path.read_bytes()
        boundary = "shorts_boundary_7f3a"
        meta = json.dumps({"name": path.name, "parents": [folder_id]}).encode()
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
        status, resp = call(
            "POST",
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name,webViewLink",
            data=body,
            headers={"Content-Type": f"multipart/related; boundary={boundary}"},
        )
        if status not in (200, 201):
            print("UPLOAD_FAIL", path.name, status, resp[:300].decode("utf-8", "replace"))
            return 6
        info = json.loads(resp)
        print("UPLOADED", info.get("name"), info.get("id"), info.get("webViewLink", ""))

    status, body = call(
        "GET",
        f"https://www.googleapis.com/drive/v3/files/{folder_id}?fields=id,name,webViewLink",
    )
    if status == 200:
        print("FOLDER_LINK", json.loads(body).get("webViewLink", ""))
    print("ALL_UPLOADED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
