#!/usr/bin/env python3
import json
import subprocess
import urllib.error
import urllib.request

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
PROJECT = "gen-lang-client-0840469163"
MODELS = [
    "imagen-3.0-generate-001",
    "imagen-3.0-generate-002",
    "imagen-3.0-fast-generate-001",
    "imagen-3.0-capability-001",
    "imagen-4.0-generate-preview-06-06",
    "imagegeneration@006",
]


def main() -> None:
    tok = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
    for m in MODELS:
        url = (
            f"https://us-central1-aiplatform.googleapis.com/v1/projects/{PROJECT}"
            f"/locations/us-central1/publishers/google/models/{m}:predict"
        )
        body = json.dumps(
            {
                "instances": [{"prompt": "YouTube tech thumbnail, abstract code, 16:9"}],
                "parameters": {"sampleCount": 1, "aspectRatio": "16:9"},
            }
        ).encode()
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                print(m, "OK", r.status)
        except urllib.error.HTTPError as e:
            print(m, "ERR", e.code, e.read()[:300].decode("utf-8", "replace"))


if __name__ == "__main__":
    main()