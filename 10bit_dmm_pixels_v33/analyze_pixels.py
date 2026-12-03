"""Analyze v33 DMM samples offline; never accesses the camera."""
import argparse
import collections
import math
import re
import struct
from pathlib import Path


HEADER = re.compile(
    r"^== V16 pixels extent (0x[0-9a-f]+) base (0x[0-9a-f]+) "
    r"offset (0x[0-9a-f]+) round (\d+) grade (\d+) len (0x[0-9a-f]+)$"
)


def entropy(data):
    counts = collections.Counter(data)
    total = len(data)
    return -sum((n / total) * math.log2(n / total) for n in counts.values())


def parse(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    samples = {}
    i = 0
    while i < len(lines):
        match = HEADER.match(lines[i])
        if not match:
            i += 1
            continue
        extent, base, offset, round_no, grade, size = match.groups()
        data = bytearray()
        i += 1
        while i < len(lines) and lines[i] != "== end V16 pixels":
            row = re.match(r"^0x[0-9a-f]{8} ([0-9a-f]+)$", lines[i])
            if row:
                data.extend(bytes.fromhex(row.group(1)))
            i += 1
        if len(data) != int(size, 16):
            raise ValueError(f"short sample at {base}+{offset}: {len(data)}")
        samples[(base, offset, int(round_no))] = (extent, int(grade), bytes(data))
        i += 1
    return samples


def pct(n, d):
    return 100.0 * n / d if d else 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    samples = parse(args.capture)
    if not samples:
        raise SystemExit("No complete V16 pixel samples found")
    for key in sorted(samples):
        base, offset, round_no = key
        extent, grade, data = samples[key]
        words = struct.unpack("<%dH" % (len(data) // 2), data)
        lo6 = sum((word & 0x3F) == 0 for word in words)
        lo8 = sum((word & 0xFF) == 0 for word in words)
        le10 = sum(word <= 1023 for word in words)
        print(
            f"base={base} offset={offset} round={round_no} grade={grade} "
            f"entropy={entropy(data):.3f} unique_bytes={len(set(data))} "
            f"u16<=1023={pct(le10,len(words)):.2f}% "
            f"u16_low6_zero={pct(lo6,len(words)):.2f}% "
            f"u16_low8_zero={pct(lo8,len(words)):.2f}%"
        )
    print("\nTemporal changes:")
    pairs = sorted({(base, offset) for base, offset, _ in samples})
    for base, offset in pairs:
        a = samples.get((base, offset, 0))
        b = samples.get((base, offset, 1))
        if not a or not b:
            continue
        changed = sum(x != y for x, y in zip(a[2], b[2]))
        print(f"base={base} offset={offset} changed={changed}/{len(a[2])} ({pct(changed,len(a[2])):.2f}%)")
    print("Interpretation: low6=100% suggests 10-bit values left-aligned in 16 bits; "
          "low8=100% suggests only 8 effective bits. Packed formats require a later spatial test.")


if __name__ == "__main__":
    main()
