#!/usr/bin/env python3
"""Generate all thumbs → zip → Drive (serial)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable


def run(name: str) -> None:
    print("===", name, "===", flush=True)
    code = subprocess.call([PY, str(ROOT / name)])
    if code != 0:
        raise SystemExit(code)


def main() -> int:
    run("generate_aigeeks_thumbnails.py")
    run("package_aigeeks_thumbnails_zip.py")
    run("upload_aigeeks_thumbnails_zip_drive.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())