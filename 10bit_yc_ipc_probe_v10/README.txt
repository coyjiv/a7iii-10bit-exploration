Sony ILCE-7M3 4.04 — YC IPC probe v10 (read-only)
Place folder alongside existing tools/ and .venv/ directories.
Run build.cmd then run.cmd. No recording needed. Return entire dump ZIP.
This iteration reads /usr/kmod/liro.ko (up to 192 KiB), section addresses,
module symbols for liro and osal_uipc, and previous IPC diagnostics.
The v9 dump does not list /proc/kcore; no kernel virtual-memory read is
attempted and no unverified physical translation is used. The queue slot
0x5F04C4FC was calculated from v9; its live contents remain unknown.
Purpose: find LIRO routing code and registration sites for queue 0x003C.
A remote processor or dynamic callback may require additional evidence.
Optional: py extract.py <dump.zip> (outputs module_samples, partial suffix).
Extractor validates complete ARM ELF ET_REL files and section bounds.
LEVEL=1 enforced; no firmware or register writes; temporary result only.
Clang/LLD ARM compile checked; Zig and camera execution not tested.
