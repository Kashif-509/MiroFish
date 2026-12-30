#!/usr/bin/env python3
"""Quick Imagen 3 probe (no token printed)."""
import base64
import json
import subprocess
import urllib.request

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
PROJECT = "gen-lang-client-0840469163"
LOCATION = "us-central1"
MODEL = "imagen-3.0-generate-002"
URL = (
    f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT}"
    f"/locations/{LOCATION}/publishers/google/models/{MODEL}:predict"
)


def main() -> int:
    tok = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
    body = json.dumps(
        {
            "instances": [
                {
                    "prompt": (
                        "YouTube thumbnail, 16:9, cinematic tech: green pytest checkmarks "
                        "turning red on one line of Python code, dark IDE, high contrast, "
                        "no watermark, no readable paragraph text, sharp focus"
                    )
                }
            ],
            "parameters": {
                "sampleCount": 1,
                "aspectRatio": "16:9",
                "personGeneration": "dont_allow",
                "safetySetting": "block_medium_and_above",
                "addWatermark": False,
            },
        }
    ).encode()
    req = urllib.request.Request(
        URL,
        data=body,
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read())
    preds = data.get("predictions") or data.get("generatedImages") or []
    if not preds:
        print("NO_PRED", json.dumps(data)[:800])
        return 1
    img_b64 = preds[0].get("bytesBase64Encoded") or preds[0].get("image", {}).get("bytesBase64Encoded")
    if not img_b64:
        print("NO_BYTES", json.dumps(preds[0])[:400])
        return 2
    out = __file__.replace("imagen_probe.py", "imagen_probe_out.png")
    with open(out, "wb") as f:
        f.write(base64.b64decode(img_b64))
    print("OK", out, len(base64.b64decode(img_b64)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())