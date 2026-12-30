#!/usr/bin/env python3
"""Add Google Cloud TTS narration and mux ep03 scenes (16:9, 7.5s trim)."""
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from ai_unlocked_ep03_narration import CHAPTERS, SCENES

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
GSUTIL = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gsutil.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
PROJECT = "gen-lang-client-0840469163"
BUCKET = "gs://ai-agents-5hr-707337266946/ai_unlocked_ep03"
ROOT = Path(r"C:\Users\Kashif\AppData\Local\Temp\ai_unlocked_ep03_mux")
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


def tts(text: str, tok: str, out: Path) -> Path:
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
    return out


def list_scene_videos() -> dict[str, str]:
    lines = subprocess.check_output(
        [GSUTIL, "ls", f"{BUCKET}/raw/scene*/**/sample_0.mp4"],
        text=True,
    ).splitlines()
    out: dict[str, str] = {}
    for uri in lines:
        uri = uri.strip()
        if not uri.startswith("gs://"):
            continue
        for part in uri.split("/"):
            if part.startswith("scene") and part[5:].isdigit():
                sid = part.replace("scene", "").zfill(2)
                out[sid] = uri
    return out


def srt_line(text: str, path: Path) -> Path:
    path.write_text("1\n00:00:00,200 --> 00:00:07,500\n" + text + "\n", encoding="utf-8")
    return path


def mux_scene(sid: str, video: Path, audio: Path, say: str, tok: str) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    trimmed = ROOT / f"scene{sid}_trim.mp4"
    final = ROOT / f"AI_Unlocked_ep03_scene{sid}_16x9.mp4"
    srt = ROOT / f"AI_Unlocked_ep03_scene{sid}.srt"
    srt_line(say, srt)
    subprocess.run(
        [
            FFMPEG,
            "-y",
            "-i",
            str(video),
            "-t",
            "7.5",
            "-vf",
            "scale=1920:1080:flags=lanczos,fps=30",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(trimmed),
        ],
        check=True,
    )
    subprocess.run(
        [
            FFMPEG,
            "-y",
            "-i",
            str(trimmed),
            "-i",
            str(audio),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final),
        ],
        check=True,
    )
    subprocess.run([GSUTIL, "cp", str(final), f"{BUCKET}/final/scene{sid}/AI_Unlocked_ep03_scene{sid}_16x9.mp4"], check=True)
    subprocess.run([GSUTIL, "cp", str(srt), f"{BUCKET}/final/scene{sid}/AI_Unlocked_ep03_scene{sid}.srt"], check=True)
    subprocess.run([GSUTIL, "cp", str(audio), f"{BUCKET}/audio/scene{sid}.mp3"], check=True)


def chapter_audio(tok: str) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    for ch in CHAPTERS:
        mp3 = ROOT / f"ep03_Chapter{ch['id']}_30s.mp3"
        tts(ch["say"], tok, mp3)
        srt = ROOT / f"ep03_Chapter{ch['id']}.srt"
        srt.write_text(f"1\n00:00:00,000 --> 00:00:30,000\n{ch['say']}\n", encoding="utf-8")
        subprocess.run([GSUTIL, "cp", str(mp3), f"{BUCKET}/audio/chapter{ch['id']}.mp3"], check=True)
        subprocess.run([GSUTIL, "cp", str(srt), f"{BUCKET}/audio/chapter{ch['id']}.srt"], check=True)
        log(f"CHAPTER {ch['id']} audio uploaded")


def scene_on_gcs(sid: str) -> bool:
    final_uri = f"{BUCKET}/final/scene{sid}/AI_Unlocked_ep03_scene{sid}_16x9.mp4"
    return subprocess.run([GSUTIL, "stat", final_uri], capture_output=True).returncode == 0


def main() -> int:
    tok = token()
    chapter_audio(tok)
    sources = list_scene_videos()
    log(f"FOUND {len(sources)} raw clips")
    for scene in SCENES:
        sid = scene["id"]
        if scene_on_gcs(sid):
            log(f"scene{sid} SKIP already on GCS")
            continue
        uri = sources.get(sid)
        if not uri:
            log(f"scene{sid} SKIP no video yet")
            continue
        raw = ROOT / f"scene{sid}_raw.mp4"
        if not raw.exists():
            subprocess.run([GSUTIL, "cp", uri, str(raw)], check=True)
        mp3 = ROOT / f"scene{sid}.mp3"
        if not mp3.exists():
            tts(scene["say"], tok, mp3)
        try:
            mux_scene(sid, raw, mp3, scene["say"], tok)
            log(f"scene{sid} MUXED UPLOADED")
        except subprocess.CalledProcessError as exc:
            log(f"scene{sid} mux fail {exc}")
    full_txt = " ".join(c["say"] for c in CHAPTERS)
    full_mp3 = ROOT / "ep03_Full_Narration_3min.mp3"
    tts(full_txt, tok, full_mp3)
    subprocess.run([GSUTIL, "cp", str(full_mp3), f"{BUCKET}/audio/ep03_Full_Narration_3min.mp3"], check=True)
    log(f"DONE scenes_muxed={len(list_scene_videos())}")
    try:
        finals = subprocess.check_output(
            [GSUTIL, "ls", f"{BUCKET}/final/**/AI_Unlocked_ep03_scene*_16x9.mp4"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        n_final = len([ln for ln in finals.splitlines() if ln.strip().startswith("gs://")])
    except subprocess.CalledProcessError:
        n_final = 0
    if n_final >= 24:
        comb = Path(__file__).resolve().parent / "combine_ai_unlocked_ep03_longform.py"
        log("combining long-form master")
        subprocess.run([sys.executable, str(comb)], check=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
