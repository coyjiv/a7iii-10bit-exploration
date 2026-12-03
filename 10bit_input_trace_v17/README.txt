Sony ILCE-7M3 4.04 — input trace v17 (read-only)
Place folder beside existing tools/ and .venv/. Run build.cmd then run.cmd.
Return whole dump ZIP. Keep current AVC/Imola patch state and video mode.
No recording required. No writes to camera memory or registers.

Checks the existing firmware identity, reserved RAM token, and exact 8-byte
code anchor from v16. Dumps 16 KiB around 0x63689898 / 0x636898D0,
1 KiB around AVC record 13, and 2 KiB around the Imola table record.
Scans confirmed av-cam reservation for Thumb BL and unconditional B.W
references to either function and aligned absolute pointers (with or without
Thumb bit). Up to 96 contexts, 384 bytes each, including 192 bytes preceding
each site. Reports total hits and read failures; raw hits may be data rather
than instructions. Indirect register calls and other encodings are not
resolved by this scan. No candidate pointers are dereferenced. The scan does
not capture live register r1; that must be inferred from validated call sites.
Retains prior AVC/DFE snapshots; disables expensive DMM and pixel probes.
Optional: py extract.py <dump.zip> --out v17_extracted
ARM Clang/LLD compiled locally. Zig and camera execution not tested.
