#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
c = json.loads((ROOT / "aigeeks_youtube_catalog.json").read_text(encoding="utf-8"))
w = ROOT / "aigeeks_thumbnails_work"
variants = ("A_cinematic", "B_ui_diagram", "C_before_after")
for v in c:
    d = w / f"{v['id']}_{v['slug']}"
    n = sum(1 for p in variants if (d / f"thumb_{p}_4K.png").is_file()) if d.is_dir() else 0
    st = "DONE" if n == 3 else ("PARTIAL" if n else "—")
    print(f"{v['id']}  {n}/3  {st:7}  {v['title']}")
tot = sum(
    sum(1 for p in variants if (w / f"{v['id']}_{v['slug']}" / f"thumb_{p}_4K.png").is_file())
    for v in c
)
print(f"\nTOTAL {tot}/90 images")