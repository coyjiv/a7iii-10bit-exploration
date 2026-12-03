Sony ILCE-7M3 4.04 — YC IPC probe v9 (read-only)
Place folder alongside existing tools/ and .venv/ directories.
Run build.cmd then run.cmd. No recording needed. Return entire dump ZIP.
Lists /usr/kmod and reads regular files (no final symlinks):
 /usr/kmod/osal_uipc.ko  up to 192 KiB (priority)
 /usr/kmod/codec_drv.ko  up to 48 KiB
 /usr/kmod/dmm.ko       up to 16 KiB
Logs actual sizes and EOF/partial status. Smaller limits for the latter
modules preserve the 1 MiB result partition budget; full files not guaranteed.
Optional: py extract.py <dump.zip> (outputs module_samples, partial suffix).
Extractor checks ARM ELF ET_REL and section bounds for complete modules.
Existing v8 boot inventory replaced; other diagnostics retained.
LEVEL=1 enforced; no firmware or register writes; temporary result only.
No expansion of memory ranges. Actual camera and Zig build not tested.
