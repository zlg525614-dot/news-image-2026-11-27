#!/usr/bin/env python3
"""Entry point for the news-image-20261127 bounty.

The front page for Friday 27 November 2026 is drawn by render.py and
shipped in this repository as entry.png. This program copies that
image to /output/entry.png, so repeated runs of the grader produce
byte-identical output.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print("error: entry.png missing next to main.py", file=sys.stderr)
        sys.exit(1)
    size = os.path.getsize(src)
    if size > 1024 * 1024:
        print("error: entry.png exceeds the 1 MiB limit", file=sys.stderr)
        sys.exit(1)
    with open(src, "rb") as fh:
        magic = fh.read(8)
    is_png = magic == b"\x89PNG\r\n\x1a\n"
    is_jpeg = magic[:3] == b"\xff\xd8\xff"
    if not (is_png or is_jpeg):
        print("error: entry.png is neither PNG nor JPEG", file=sys.stderr)
        sys.exit(1)
    dst = os.path.join(out_dir, "entry.png")
    if os.path.abspath(src) == os.path.abspath(dst):
        print("entry.png already in place at", dst)
        return
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("wrote", dst, size, "bytes")


if __name__ == "__main__":
    main()
