#!/usr/bin/env python3
"""Apply the patch to MathType.exe 7.12.2.466 (32-bit).

Usage:
    python build_patch14.py [SOURCE_EXE] [OUTPUT_EXE]

Defaults:
    SOURCE = ./MathType.original.exe
    OUTPUT = ./MathType.patched.exe
"""

import hashlib
import os
import sys

FINAL_SHA = "b615eca512d2ac6fa3f69d3f95e28d79bb8265ee66e6489e094c65f71ae48e4c"


def va2off(va):
    return 0x400 + (va - 0x401000)


def build(source, output):
    data = bytearray(open(source, "rb").read())

    o1 = va2off(0x6A0BE4)
    old1 = bytes.fromhex("0f 84 99 00 00 00")
    assert bytes(data[o1:o1 + 6]) == old1, f"patch 1 bytes mismatch at 0x{o1:X}"
    data[o1:o1 + 6] = b"\x90" * 6

    o2 = va2off(0x6AC222)
    old2 = bytes.fromhex("c7 42 15 00 00 01 00")
    assert bytes(data[o2:o2 + 7]) == old2, f"patch 2 bytes mismatch at 0x{o2:X}"
    data[o2:o2 + 7] = bytes.fromhex("e9 89 6d 02 00 90 90")

    co = va2off(0x6D2FB0)
    assert bytes(data[co:co + 32]) == b"\xcc" * 32, f"code cave not empty at 0x{co:X}"
    cave = bytes.fromhex(
        "50 c7 42 15 00 00 00 00 80 38 45 75 0a"
        "80 78 06 20 75 04 c6 42 17 02 58 e9 5c 92 fd ff"
    )
    data[co:co + len(cave)] = cave

    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    with open(output, "wb") as fh:
        fh.write(data)

    sha = hashlib.sha256(data).hexdigest()
    print(f"output: {output}")
    print(f"SHA256: {sha}")
    if sha != FINAL_SHA:
        raise SystemExit("[FAIL] unexpected hash; do not use this output")
    print("[OK]")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "MathType.original.exe")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "MathType.patched.exe")
    build(src, dst)
