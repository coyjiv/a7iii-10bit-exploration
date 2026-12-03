Sony ILCE-7M3 4.04 — YC IPC probe v7 (read-only)
Place this folder alongside existing tools/ and .venv/ directories.
Run build.cmd then run.cmd. No recording needed. Return complete dump ZIP.
Optional: py extract.py <dump.zip>
Searches /lib/modules, /usr/lib/modules, /lib, /usr/lib, /usr/local/lib,
and /system for osal_uipc.ko or osal-uipc.ko. Bounded depth (7), directories
(512), entries (16000), and file size (192 KiB). Skips directory symlinks.
Status 0 = no complete candidate found, 1 = complete ELF, 2 = incomplete.
The limited flag denotes search bounds reached. Compressed or embedded modules
are not extracted. Only actual EOF produces the completion marker.
Extractor verifies offsets, length, ARM ET_REL identity and section bounds.
Existing diagnostics retained; replaces v6 userspace ELF extraction.
No firmware, register or /dev/mem writes; LEVEL=1 enforced. Existing temporary
result-file writes retained. No expansion of memory ranges.
Host ARM Clang/LLD build tested (soft-float cortex-a5); Zig/loader/camera not tested here.
