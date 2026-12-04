#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261204 entry.

Copies the pre-drawn front page (entry.png, next to this file) to
/output/entry.png. Standard library only, no network, deterministic:
every run writes the same bytes.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    if not SRC.is_file():
        print(f"entry.png not found next to main.py ({SRC})", file=sys.stderr)
        return 1
    shutil.copyfile(SRC, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
