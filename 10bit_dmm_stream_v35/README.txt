Sony A7 III 4.04 - v35 read-only DMM stream-memory probe.

Purpose
Sample the three live 2 MiB DMM allocations that v34 identified as open units
of type 0x34a, rather than AVC profile bytes or YC/flag1. The probe validates
the exact parent, extent and open-unit records before and after every read. It
samples two allocations at three bounded offsets twice.

Safety
V35 performs no /dev/mem writes. Reads are limited to validated System RAM
extents published by /proc/udm. Allocation identity is rechecked around every
8 KiB sample. The usual firmware identity guards remain.

Build
  build.cmd

Run in Full HD profile 13 with a live image, then analyze:
  py analyze_pixels.py camera_private\M3K2_*_dump\m3og_result.txt

Success criterion
Success requires identifying changing image-like memory and a reproducible
packing signature with more than 8 effective bits. Random/control allocations
and a 10-bit encoder container are not sufficient.
