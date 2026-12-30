#!/usr/bin/env python3
import base64
import json
import subprocess
import urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
PROJECT = "gen-lang-client-0840469163"
MODEL = "gemini-2.5-flash-image"
URL = (
    f"https://us-central1-aiplatform.googleapis.com/v1/projects/{PROJECT}"
    f"/locations/us-central1/publishers/google/models/{MODEL}:generateContent"
)
OUT = Path(r"D:\Projects\AI\gogole cloud\thumb_test_raw.png")


def main() -> None:
    tok = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
    body = json.dumps(
        {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                "Generate ONLY one image. 16:9 landscape YouTube thumbnail. "
                                "Topic: AI pytest tests failing after one line change. "
                                "Dark IDE, red and green test indicators, cinematic lighting, "
                                "no logos, no long readable text, ultra sharp."
                            )
                        }
                    ],
                }
            ],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {"aspectRatio": "16:9"},
            },
        }
    ).encode()
    req = urllib.request.Request(
        URL,
        data=body,
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read())
    for p in data["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            raw = base64.b64decode(p["inlineData"]["data"])
            OUT.write_bytes(raw)
            print("WROTE", OUT, len(raw), p["inlineData"].get("mimeType"))
            return
    print("NO_IMAGE", json.dumps(data)[:500])


if __name__ == "__main__":
    main()