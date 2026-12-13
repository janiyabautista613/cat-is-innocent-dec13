#!/usr/bin/env python3
"""Entry point: copy the committed picture to the grader's output path.

The image (entry.png, drawn by draw.py) ships in this repository as a
binary file. This program is standard-library only and simply copies it
to $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set, otherwise to
/output/entry.png, falling back to ./output/entry.png if /output is not
writable (local runs).
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        dest = os.path.join(out_dir, "entry.png")
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(src, dest)
        return 0

    try:
        os.makedirs("/output", exist_ok=True)
        shutil.copyfile(src, "/output/entry.png")
    except OSError:
        fallback = os.path.join(os.getcwd(), "output")
        os.makedirs(fallback, exist_ok=True)
        shutil.copyfile(src, os.path.join(fallback, "entry.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
