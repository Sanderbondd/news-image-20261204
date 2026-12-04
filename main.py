#!/usr/bin/env python3
"""Entry for news-image-20261204: the poster is entry.png (five verified
stories from Friday 4 December 2026); this program copies it to
/output/entry.png.

A news-image-daily entry in Python 3.13, standard library only: its image
is the entry.png beside this file, and the program copies it to the output
directory. The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by
1024 pixels, and the judge sees exactly the bytes copied.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(path):
    """Width and height from a PNG IHDR or a JPEG frame header, else None."""
    with open(path, "rb") as fh:
        head = fh.read(min(os.path.getsize(path), 4 * 1024 * 1024))
    png_sig = b"\x89PNG\r\n\x1a\n"
    if len(head) >= 24 and head[:8] == png_sig and head[12:16] == b"IHDR":
        w, h = struct.unpack(">II", head[16:24])
        return w, h
    if len(head) < 3 or head[0:2] != b"\xff\xd8":
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", head[at + 5:at + 9])
            return w, h
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def gate_warnings(path):
    """One line per gate limit the picture is past; none when within them."""
    n = os.path.getsize(path)
    size = picture_size(path)
    found = []
    if n > MAX_BYTES:
        found.append(
            f"picture cap: entry.png is {n:,} bytes (max {MAX_BYTES:,})")
    if size is None:
        found.append("picture: entry.png is neither a PNG nor a JPEG whose "
                     "size can be read (by its first bytes, whatever its "
                     "name says)")
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        found.append(f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
                     f"(max {MAX_WIDTH}x{MAX_HEIGHT})")
    elif size[0] < 1 or size[1] < 1:
        found.append(f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
                     "(min 1x1)")
    return found


def main():
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    problems = gate_warnings(SRC)
    if problems:
        facts = (f"{os.path.getsize(SRC):,} bytes, "
                 f"{picture_size(SRC)[0]}x{picture_size(SRC)[1]} pixels"
                 if picture_size(SRC) else
                 f"{os.path.getsize(SRC):,} bytes")
        print(f"main.py: copied entry.png ({facts}), but the gate refuses "
              f"it ({len(problems)} reason{'s' if len(problems) != 1 else ''}):",
              file=sys.stderr)
        for line in problems:
            print(f"  {line}", file=sys.stderr)


if __name__ == "__main__":
    main()
