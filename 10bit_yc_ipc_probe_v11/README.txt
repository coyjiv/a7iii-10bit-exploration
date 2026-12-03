Sony ILCE-7M3 4.04 — YC IPC probe v11 (read-only)
Place folder alongside existing tools/ and .venv/. Run build.cmd then run.cmd.
No recording required. Return entire dump ZIP.
New: exact address-conversion and kernel-boundary symbols from /proc/kallsyms,
regardless of module ownership; /system/vmlinux.bin metadata and first 64 KiB;
list /sys/module/adrs_conv/parameters. Replaces v10 LIRO file export (already obtained).
Existing IPC diagnostics and verified av-cam reads retained. LEVEL=1 enforced.
No kernel memory reads, no guessed physical translation, no firmware/register writes.
Only temporary diagnostic output is written. The image prefix may not contain
function bodies; it is intended to determine file format and plan precise reads.
Optional: py extract.py <dump.zip> (extracts kernel image sample into kernel_samples).
Clang/LLD ARM compilation checked; Zig and camera execution not tested.
