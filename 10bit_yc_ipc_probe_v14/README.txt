Sony ILCE-7M3 4.04 — DMM / YC IPC probe v14 (read-only)
Place folder alongside existing tools/ and .venv/. Run build.cmd then run.cmd.
Return entire dump ZIP. Keep previous movie mode. No recording required.
Collects full /usr/kmod/dmm.ko (128 KiB cap) and /setting/DmmConfig.bin
(96 KiB cap), DMM symbols and module sections, /proc/udm and /dev inventory,
and existing guarded DFE/AVC table snapshots. Source files first to prioritize
collection within the temporary filesystem budget. Repeated IPC scans, kernel
metadata and log copies disabled. No direct pixel-buffer reads: addresses,
plane layout and ownership are not yet validated. No new device IOCTLs.
LEVEL=1 mandatory; no camera memory writes. Only diagnostic output is written.
Optional: py extract.py <dump.zip> --out v14_extracted
Extractor checks offsets, full file size and EOF; outputs hashes and ARM ELF
identity check. No conclusion about actual pixel precision is made from DMM
configuration alone. ARM Clang/LLD compile tested; Zig and camera untested.
