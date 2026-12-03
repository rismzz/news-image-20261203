#!/usr/bin/env python3
"""Entry program for news-image-20261203 (Python 3.13, stdlib only).

Verifies entry.png (PNG magic, IHDR chunk, 1024x1024, at most 1 MiB) and
copies it byte-for-byte to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
No network, no writes outside the output directory. Deterministic.
"""
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576


def fail(msg):
    print("entry.png FAIL:", msg, file=sys.stderr)
    sys.exit(1)


def main():
    if not os.path.exists(SRC):
        fail("entry.png not found next to main.py")
    data = open(SRC, "rb").read()
    if len(data) > MAX_BYTES:
        fail(f"{len(data)} bytes exceeds 1 MiB")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("not a PNG (bad magic bytes)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("no IHDR chunk where a PNG header belongs")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if ihdr_len != 13:
        fail(f"IHDR length is {ihdr_len}, expected 13")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        fail(f"size is {width}x{height}, expected 1024x1024")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, out)
    check = open(out, "rb").read()
    if hashlib.sha256(check).hexdigest() != hashlib.sha256(data).hexdigest():
        fail("copied bytes differ from entry.png")
    print(f"entry.png OK: 1024x1024, {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:12]}...")


if __name__ == "__main__":
    main()
