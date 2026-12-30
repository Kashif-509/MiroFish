#!/usr/bin/env python3
import json
import subprocess
import urllib.error
import urllib.request

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
PROJECT = "gen-lang-client-0840469163"
MODELS = [
    "gemini-2.0-flash-preview-image-generation",
    "gemini-2.5-flash-image-preview",
    "gemini-2.5-flash-image",
    "gemini-3-pro-image-preview",
    "imagen-4.0-ultra-generate-001",
]


def vertex_generate(model: str, tok: str) -> None:
    url = (
        f"https://us-central1-aiplatform.googleapis.com/v1/projects/{PROJECT}"
        f"/locations/us-central1/publishers/google/models/{model}:generateContent"
    )
    body = json.dumps(
        {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                "Generate a 16:9 YouTube thumbnail image only: dark tech, "
                                "Python code, neon accents, no text paragraphs"
                            )
                        }
                    ],
                }
            ],
            "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
        }
    ).encode()
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.loads(r.read())
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            imgs = [p for p in parts if "inlineData" in p]
            print(model, "vertex", "OK", "images", len(imgs))
    except urllib.error.HTTPError as e:
        print(model, "vertex", "ERR", e.code, e.read()[:250].decode("utf-8", "replace"))


def main() -> None:
    tok = subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()
    for m in MODELS:
        vertex_generate(m, tok)


if __name__ == "__main__":
    main()