#!/usr/bin/env python3
"""Entry program: copy the bundled broadsheet image to /output/entry.png.

Stdlib only, no network, no clock. Validates the PNG header, size limit and
dimensions before an atomic copy, so two runs write identical bytes.
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"
MAX_BYTES = 1024 * 1024
EXPECTED_SHA256 = "58b7418c2af7adf3b522aa49660741997d96751961b5dce978f69ce1ceece88d"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    try:
        with open(SRC, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return fail(f"cannot read bundled image: {exc}")
    if len(data) > MAX_BYTES:
        return fail(f"image is {len(data)} bytes, over the 1 MiB limit")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return fail("bundled image is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024:
        return fail(f"image is {width}x{height}, over 1024x1024")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        return fail("bundled image checksum mismatch")
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    tmp = DST + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, DST)
    print(f"wrote {DST} ({len(data)} bytes, {width}x{height}, sha256 {digest[:12]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
