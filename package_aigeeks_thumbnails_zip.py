#!/usr/bin/env python3
"""Zip aigeeks_thumbnails_work into one archive for Drive."""
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "aigeeks_thumbnails_work"
OUT = ROOT / f"AIGeeks_YouTube_Thumbnails_4K_{date.today().isoformat()}.zip"


def main() -> int:
    if not SRC.is_dir():
        print("MISSING", SRC)
        return 1
    folders = sorted([p for p in SRC.iterdir() if p.is_dir()])
    if not folders:
        print("NO_FOLDERS")
        return 2
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        readme = (
            "AIGeeks YouTube thumbnail pack\n"
            "Per video folder: thumb_*_4K.png (3840x2160) and thumb_*_YouTube_1280.jpg (optimized)\n"
            "Generated via Vertex gemini-2.5-flash-image + ffmpeg upscale\n"
        )
        zf.writestr("README.txt", readme)
        count = 0
        for folder in folders:
            for f in sorted(folder.iterdir()):
                if f.is_file():
                    arc = f"AIGeeks_Thumbnails_4K/{folder.name}/{f.name}"
                    zf.write(f, arc)
                    count += 1
    print("ZIP", OUT, "files", count, "bytes", OUT.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())