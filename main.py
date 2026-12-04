#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261204 density entry.

The front page is pre-drawn by render.py and shipped as entry.png next
to this file. This program only copies it to the output directory, so it
needs nothing but the standard library, never touches the network, and
writes the exact same bytes on every run.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys
from pathlib import Path

IMAGE_NAME = "entry.png"


def entry_image_path() -> Path:
    return Path(__file__).resolve().parent / IMAGE_NAME


def output_path() -> Path:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / IMAGE_NAME


def main() -> int:
    src = entry_image_path()
    if not src.is_file():
        print(f"missing {IMAGE_NAME} next to main.py: {src}", file=sys.stderr)
        return 1
    dest = output_path()
    shutil.copyfile(src, dest)
    print(f"copied {src} -> {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
