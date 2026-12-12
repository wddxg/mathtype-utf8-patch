#!/usr/bin/env python3
"""Verify that a MathType.exe file is the expected patch14 output."""

import hashlib
import os
import sys

FINAL_SHA = "b615eca512d2ac6fa3f69d3f95e28d79bb8265ee66e6489e094c65f71ae48e4c"


def va2off(va):
    return 0x400 + (va - 0x401000)


CHECKS = [
    (va2off(0x6A0BE4), 0, bytes.fromhex("90 90 90 90 90 90"), "patch 1 NOPs"),
    (va2off(0x6AC222), 0, bytes.fromhex("e9 89 6d 02 00 90 90"), "hook jmp"),
    (va2off(0x6D2FB0), 0, bytes.fromhex(
        "50 c7 42 15 00 00 00 00 80 38 45 75 0a"
        "80 78 06 20 75 04 c6 42 17 02 58 e9 5c 92 fd ff"
    ), "code cave"),
]


def main(path):
    data = open(path, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    ok = True
    print(f"file: {path}")
    print(f"size: {len(data)} bytes")
    print(f"SHA256: {sha}")
    if sha == FINAL_SHA:
        print("[OK] SHA256 matches patch14")
    else:
        print("[FAIL] SHA256 does not match patch14")
        ok = False

    for off, skip, expected, label in CHECKS:
        actual = data[off + skip:off + skip + len(expected)]
        if actual == expected:
            print(f"[OK] {label} @ file 0x{off:X}")
        else:
            print(f"[FAIL] {label} @ file 0x{off:X}: {actual.hex()} != {expected.hex()}")
            ok = False

    if ok:
        print("\nAll checks passed.")
        return 0
    print("\nVerification failed.")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: {os.path.basename(sys.argv[0])} <MathType.exe>")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
