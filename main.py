#!/usr/bin/env python3
"""news-image-20261203 entrypoint: verify entry.png and stage it.

Checks, in order: file present, size cap, PNG signature, IHDR chunk
(length 13, 1024x1024), then copies the bytes to the output directory
and confirms the copy with a SHA-256 comparison. Standard library
only; no network access, no writes outside the output directory.
"""

from pathlib import Path
import hashlib
import os
import struct
import sys

BASE = Path(__file__).resolve().parent
IMAGE = BASE / "entry.png"
LIMIT = 1_048_576
WANT = (1024, 1024)
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def die(reason):
    print(f"entry.png FAIL: {reason}", file=sys.stderr)
    raise SystemExit(1)


def read_image():
    if not IMAGE.is_file():
        die("entry.png is missing next to main.py")
    blob = IMAGE.read_bytes()
    if len(blob) > LIMIT:
        die(f"{len(blob)} bytes is over the 1 MiB cap")
    return blob


def inspect(blob):
    """Validate the PNG header; return the (width, height) pair."""
    if blob[:8] != SIGNATURE:
        die("bad PNG signature")
    if len(blob) < 33:
        die("file too short for a PNG header")
    (chunk_len,) = struct.unpack(">I", blob[8:12])
    if blob[12:16] != b"IHDR" or chunk_len != 13:
        die("IHDR chunk missing or malformed")
    dims = struct.unpack(">II", blob[16:24])
    if dims != WANT:
        die(f"dimensions are {dims[0]}x{dims[1]}, want 1024x1024")
    return dims


def stage(blob):
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    target.write_bytes(blob)
    if hashlib.sha256(target.read_bytes()).hexdigest() != \
            hashlib.sha256(blob).hexdigest():
        die("staged copy differs from entry.png")
    return target


def run():
    blob = read_image()
    inspect(blob)
    stage(blob)
    print(f"entry.png OK: 1024x1024, {len(blob)} bytes, "
          f"sha256 {hashlib.sha256(blob).hexdigest()[:12]}...")


if __name__ == "__main__":
    run()
