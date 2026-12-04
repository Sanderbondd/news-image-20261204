#!/usr/bin/env python3
"""Deliver the finished news poster to the make.fun output folder.

This script is the entrypoint of the news-image-20261204 entry. It does
one narrow job: take the rendered poster (``entry.png`` sitting next to
this file), copy it to ``$MAKEFUN_OUTPUT_DIR/entry.png`` (falling back to
``/output/entry.png``), and prove the copy is a whole, valid PNG of the
required size before it reports success.

It uses only the Python standard library and never touches the network.
"""

import argparse
import hashlib
import os
import shutil
import struct
import sys

# The bounty fixes the poster format; anything else is rejected.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
BYTE_LIMIT = 1_048_576  # 1 MiB
SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
FALLBACK_OUTPUT = "/output"


def _png_dimensions(blob: bytes) -> tuple[int, int]:
    """Pull width and height out of a PNG's IHDR chunk.

    Raises ValueError when the bytes are not a recognisable PNG.
    """
    signature = b"\x89PNG\r\n\x1a\n"
    if len(blob) < 33 or not blob.startswith(signature):
        raise ValueError("not a PNG file (bad or missing PNG signature)")
    chunk_len = struct.unpack(">I", blob[8:12])[0]
    chunk_kind = blob[12:16]
    if chunk_kind != b"IHDR" or chunk_len < 13:
        raise ValueError("not a PNG file (first chunk is not a valid IHDR)")
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def _sha256(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def _locate_source() -> str:
    """Return the path of the poster next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(candidate):
        raise FileNotFoundError(
            f"poster not found beside this script: {candidate!r} "
            "(run draw.py first to render it)"
        )
    return candidate


def _resolve_output_dir() -> str:
    """Pick the destination folder from the environment, with a fallback."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or FALLBACK_OUTPUT
    return os.path.abspath(chosen)


def _inspect(blob: bytes) -> None:
    """Enforce the bounty gate: whole PNG, <= 1 MiB, 1024 x 1024."""
    if len(blob) > BYTE_LIMIT:
        raise ValueError(
            f"poster is {len(blob)} bytes, over the 1 MiB limit "
            f"({BYTE_LIMIT} bytes)"
        )
    width, height = _png_dimensions(blob)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"poster is {width}x{height}, but the bounty requires "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )


def _deliver(source_path: str, output_dir: str) -> str:
    """Copy the poster, then re-read the copy and prove it matches."""
    with open(source_path, "rb") as handle:
        payload = handle.read()

    _inspect(payload)

    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, DEST_NAME)
    shutil.copyfile(source_path, target)

    with open(target, "rb") as handle:
        delivered = handle.read()
    if _sha256(delivered) != _sha256(payload):
        raise ValueError(
            "copied file does not match the source poster "
            "(checksum mismatch after copy)"
        )
    _inspect(delivered)
    return target


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="main.py",
        description=(
            "Copy the rendered 1024x1024 news poster (entry.png) into "
            "$MAKEFUN_OUTPUT_DIR, checking size and dimensions first."
        ),
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help=(
            "After copying, re-read the delivered file from disk and "
            "re-run the size/dimension gate on it, instead of only "
            "trusting the copy step."
        ),
    )
    return parser


def run(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        source = _locate_source()
        out_dir = _resolve_output_dir()
        placed = _deliver(source, out_dir)
    except (FileNotFoundError, ValueError, OSError) as problem:
        print(f"main.py: error: {problem}", file=sys.stderr)
        return 1

    with open(placed, "rb") as handle:
        blob = handle.read()
    width, height = _png_dimensions(blob)
    print(
        f"entry.png delivered to {placed} "
        f"({len(blob)} bytes, {width}x{height}, sha256 {_sha256(blob)[:16]}...)"
    )
    if args.verify:
        try:
            _inspect(blob)
        except ValueError as problem:
            print(f"main.py: verify failed: {problem}", file=sys.stderr)
            return 1
        print("verify: delivered poster passes the size/dimension gate")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
