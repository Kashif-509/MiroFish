#!/usr/bin/env python3
"""Google Cloud TTS + mux for AI Unlocked Ep01."""
import base64
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from ai_unlocked_ep01_narration import CHAPTERS, SCENES

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
PROJECT = "gen-lang-client-0840469163"
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep01"
ROOT = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_ep01_mux")
VOICE = "en-US-Chirp3-HD-Charon"
RATE = 1.02


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def token() -> str:
    return subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()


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
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def tts(text: str, tok: str, out: Path) -> None:
    data = post(
        "https://texttospeech.googleapis.com/v1/text:synthesize",
        {
            "input": {"text": text},
            "voice": {"languageCode": "en-US", "name": VOICE},
            "audioConfig": {"audioEncoding": "MP3", "speakingRate": RATE},
        },
        tok,
    )
    out.write_bytes(base64.b64decode(data["audioContent"]))


def list_scene_videos() -> dict[str, str]:
    out: dict[str, str] = {}
    lines = subprocess.check_output([GSUTIL, "ls", f"{BUCKET}/raw/scene*/**/sample_0.mp4"], text=True).splitlines()
    for uri in lines:
        uri = uri.strip()
        if not uri.startswith("gs://"):
            continue
        for part in uri.split("/"):
            if part.startswith("scene") and part[5:].isdigit():
                out[part.replace("scene", "").zfill(2)] = uri
    return out


def mux_scene(sid: str, video: Path, audio: Path, say: str) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    trimmed = ROOT / f"scene{sid}_trim.mp4"
    final = ROOT / f"AI_Unlocked_EP01_scene{sid}_16x9.mp4"
    srt = ROOT / f"AI_Unlocked_EP01_scene{sid}.srt"
    srt.write_text("1\n00:00:00,200 --> 00:00:07,500\n" + say + "\n", encoding="utf-8")
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(video), "-t", "7.5",
            "-vf", "scale=1920:1080:flags=lanczos,fps=30", "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(trimmed),
        ],
        check=True,
    )
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(trimmed), "-i", str(audio),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(final),
        ],
        check=True,
    )
    subprocess.run([GSUTIL, "cp", str(final), f"{BUCKET}/final/scene{sid}/AI_Unlocked_EP01_scene{sid}_16x9.mp4"], check=True)
    subprocess.run([GSUTIL, "cp", str(srt), f"{BUCKET}/final/scene{sid}/AI_Unlocked_EP01_scene{sid}.srt"], check=True)
    subprocess.run([GSUTIL, "cp", str(audio), f"{BUCKET}/audio/scene{sid}.mp3"], check=True)


def main() -> int:
    tok = token()
    ROOT.mkdir(parents=True, exist_ok=True)
    for ch in CHAPTERS:
        mp3 = ROOT / f"EP01_Chapter{ch['id']}_30s.mp3"
        tts(ch["say"], tok, mp3)
        subprocess.run([GSUTIL, "cp", str(mp3), f"{BUCKET}/audio/chapter{ch['id']}.mp3"], check=True)
    sources = list_scene_videos()
    log(f"FOUND {len(sources)} raw clips")
    for scene in SCENES:
        sid = scene["id"]
        uri = sources.get(sid)
        if not uri:
            log(f"scene{sid} SKIP")
            continue
        raw = ROOT / f"scene{sid}_raw.mp4"
        if not raw.exists():
            subprocess.run([GSUTIL, "cp", uri, str(raw)], check=True)
        mp3 = ROOT / f"scene{sid}.mp3"
        if not mp3.exists():
            tts(scene["say"], tok, mp3)
        try:
            mux_scene(sid, raw, mp3, scene["say"])
            log(f"scene{sid} MUXED")
        except subprocess.CalledProcessError as exc:
            log(f"scene{sid} FAIL {exc}")
    tts(" ".join(c["say"] for c in CHAPTERS), tok, ROOT / "EP01_Full_Narration_3min.mp3")
    subprocess.run([GSUTIL, "cp", str(ROOT / "EP01_Full_Narration_3min.mp3"), f"{BUCKET}/audio/EP01_Full_Narration_3min.mp3"], check=True)
    try:
        finals = subprocess.check_output(
            [GSUTIL, "ls", f"{BUCKET}/final/**/AI_Unlocked_EP01_scene*_16x9.mp4"], text=True, stderr=subprocess.DEVNULL
        )
        n = len([x for x in finals.splitlines() if x.strip().startswith("gs://")])
    except subprocess.CalledProcessError:
        n = 0
    if n >= 24:
        subprocess.run([sys.executable, str(Path(__file__).parent / "combine_ai_unlocked_ep01_longform.py")], check=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())