#!/usr/bin/env python3
"""10 native 9:16 software shorts via Vertex Veo + Cloud TTS. No people, no zoom-out."""
import base64, json, subprocess, time, urllib.error, urllib.request
from pathlib import Path

GCLOUD = r"C:\Users\Kashif\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
FFMPEG = r"C:\Users\Kashif\.local\bin\ffmpeg.exe"
PROJECT = "gen-lang-client-0840469163"
LOCATION = "us-central1"
MODEL = "veo-3.1-fast-generate-001"
BUCKET = "gs://ai-agents-5hr-707337266946/shorts_book"
ROOT = Path(r"C:\Users\Kashif\AppData\Local\Temp\shorts_software")
ROOT.mkdir(parents=True, exist_ok=True)
BASE = f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/{LOCATION}/publishers/google/models/{MODEL}"

TAIL = (
    " Vertical 9:16, the software fills the entire frame. Camera locked, no zoom out, no pull back, no crop. "
    "Screen recording of software only. No people, no hands, no faces, no office, no desk, no engineer. "
    "No logos, no watermarks, no paragraphs of text."
)

SHORTS = [
    {
        "id": "01",
        "prompt": "A dark app screen fills the vertical frame with three modes stacked: Summarize, Chat, Agent. Summarize lights, then Chat, then Agent. When Agent lights, a tool card appears and a result card appears under it. Software only.",
        "say": "A language model can summarize, chat, or act. An agent is the one that picks a tool, runs it, and checks the result.",
    },
    {
        "id": "02",
        "prompt": "A code editor fills the frame. A prompt template has an empty slot. The slot fills with a topic name. Under it, three example rows appear, then numbered reasoning steps. The terminal prints a short answer. No hands.",
        "say": "Run the prompt from code. Give the model a template, a few examples, and the steps to follow before it answers.",
    },
    {
        "id": "03",
        "prompt": "A long text file fills the frame, then splits into four chunks. Each chunk turns into a one-line summary card. The four cards merge into one final summary card. Dark editor, no people.",
        "say": "When the document is longer than the context window, split it, summarize every chunk, then summarize those summaries.",
    },
    {
        "id": "04",
        "prompt": "A research app fills the vertical frame. A query is at the top. Three web result cards slide in. Each card collapses into a note, and the notes merge into one research brief. UI only.",
        "say": "A research engine searches first, summarizes each source, then writes one brief from those notes. It does not invent the sources.",
    },
    {
        "id": "05",
        "prompt": "A dark graph UI fills the frame. Four nodes stacked vertically: Plan, Search, Read, Write. Edges light from top to bottom, one node at a time. The Write node shows a short brief. No people.",
        "say": "An agentic workflow is a graph, not one prompt. Plan, search, read, then write. Each step has a state.",
    },
    {
        "id": "06",
        "prompt": "A question box sits at the top of a dark app. Below it a vector database panel shows three stored chunks lighting up. The top chunk is marked as the match and an answer card cites that chunk. Software only.",
        "say": "RAG stores your documents as vectors. The question retrieves the closest chunks, and the answer is allowed to use only those.",
    },
    {
        "id": "07",
        "prompt": "A chat window fills the vertical frame. The first user line is a question. The assistant answers. A second user line says only 'what about the second one' and the assistant answers using the earlier message. No faces.",
        "say": "A Q and A bot needs memory. The next question can say 'the second one' only if the chat still remembers the first answer.",
    },
    {
        "id": "08",
        "prompt": "A search screen fills the frame. One vague question splits into three sharper query chips. Results appear under the chips, then a reranked list puts the best chunk on top. UI only, no people.",
        "say": "Do not search the raw question. Rewrite it, search a few ways, then rerank the chunks before the model answers.",
    },
    {
        "id": "09",
        "prompt": "A loop diagram fills the vertical frame: Model, Tool, Observation, Model. The Tool node flashes and a JSON card appears with a train time. The loop stops on a final answer card. Dark software UI.",
        "say": "A tool agent loops. The model decides, the tool returns data, the model reads that observation, and only then it answers.",
    },
    {
        "id": "10",
        "prompt": "A developer panel fills the frame listing tools on a server: search, calendar, book. The book tool hits a yellow gate labeled approval required and pauses. The other tools stay available. No people, no office.",
        "say": "Expose tools through an MCP server. Add a guardrail before anything is booked, sent, or deleted. Memory does not replace that gate.",
    },
]


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def token():
    return subprocess.check_output([GCLOUD, "auth", "print-access-token"], text=True).strip()


def post(url, payload, tok):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {tok}",
            "Content-Type": "application/json",
            "x-goog-user-project": PROJECT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"HTTP {e.code} {detail}") from None


def submit(item, tok):
    body = {
        "instances": [{"prompt": item["prompt"] + TAIL}],
        "parameters": {
            "aspectRatio": "9:16",
            "durationSeconds": 8,
            "sampleCount": 1,
            "personGeneration": "disallow",
            "generateAudio": False,
            "storageUri": f"{BUCKET}/raw/ep{item['id']}/",
        },
    }
    data = post(f"{BASE}:predictLongRunning", body, tok)
    item["op"] = data["name"]
    log(f"EP{item['id']} submitted {item['op'].split('/')[-1]}")


def poll(item, tok):
    data = post(f"{BASE}:fetchPredictOperation", {"operationName": item["op"]}, tok)
    if not data.get("done"):
        return None
    if data.get("error"):
        raise RuntimeError(f"EP{item['id']} veo error {data['error']}")
    return data.get("response") or data


def video_uri(item, resp):
    videos = (resp or {}).get("videos") or []
    for v in videos:
        if v.get("gcsUri"):
            return v["gcsUri"]
    raise RuntimeError(f"EP{item['id']} no gcsUri in {list((resp or {}).keys())}")


def tts(item, tok):
    url = "https://texttospeech.googleapis.com/v1/text:synthesize"
    body = {
        "input": {"text": item["say"]},
        "voice": {"languageCode": "en-US", "name": "en-US-Chirp3-HD-Charon"},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": 1.05},
    }
    data = post(url, body, tok)
    mp3 = ROOT / f"ep{item['id']}.mp3"
    mp3.write_bytes(base64.b64decode(data["audioContent"]))
    return mp3


def srt(item):
    path = ROOT / f"ep{item['id']}.srt"
    path.write_text("1\n00:00:00,200 --> 00:00:07,800\n" + item["say"] + "\n", encoding="utf-8")
    return path


def mux(item, src, mp3, srt_path):
    dst = ROOT / f"EP{item['id']}_Short_9x16.mp4"
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(src), "-i", str(mp3),
            "-vf", "scale=1080:1920:flags=lanczos,fps=30",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(dst),
        ],
        check=True,
    )
    subprocess.run(
        [GCLOUD, "storage", "cp", str(dst), f"{BUCKET}/final/EP{item['id']}_Short_9x16.mp4"],
        check=True,
    )
    subprocess.run(
        [GCLOUD, "storage", "cp", str(srt_path), f"{BUCKET}/final/EP{item['id']}_Short_9x16.srt"],
        check=True,
    )
    log(f"EP{item['id']} UPLOADED")


def main():
    tok = token()
    for item in SHORTS:
        if not item.get("op"):
            submit(item, tok)
    pending = {item["id"]: item for item in SHORTS}
    while pending:
        tok = token()
        done_ids = []
        for item in list(pending.values()):
            try:
                resp = poll(item, tok)
            except Exception as e:
                log(f"EP{item['id']} poll {e}")
                continue
            if resp is None:
                continue
            log(f"EP{item['id']} veo done")
            uri = video_uri(item, resp)
            local = ROOT / f"ep{item['id']}_raw.mp4"
            subprocess.run([GCLOUD, "storage", "cp", uri, str(local)], check=True)
            voice = tts(item, tok)
            cap = srt(item)
            mux(item, local, voice, cap)
            done_ids.append(item["id"])
        for i in done_ids:
            pending.pop(i, None)
        if pending:
            log("waiting " + ",".join(sorted(pending)))
            time.sleep(30)
    log("ALL_10_SHORTS_DONE")


if __name__ == "__main__":
    main()
