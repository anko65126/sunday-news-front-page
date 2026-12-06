#!/usr/bin/env python3
"""Copy the pre-rendered front page to /output/entry.png.

The image is rendered by draw.py (PIL) at build time and shipped in this
repository; this program only copies it, so it runs on the standard
library alone in the grading sandbox.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src) or os.path.getsize(src) > 1048576:
        raise SystemExit("entry.png missing or over the 1 MiB gate")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
