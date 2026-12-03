Sony ILCE-7M3 4.04 — YC IPC probe v8 (read-only)
Place folder alongside existing tools/ and .venv/ directories.
Run build.cmd then run.cmd. No recording needed. Return entire dump ZIP.
Lists /system, /system/sabin, /sbin, /setting and /proc/liro (names only).
Samples boot files ssboot.bin and ssboot_any.bin (4 KiB each), /sbin/init
(32 KiB), and /setting/DmmConfig.bin (16 KiB). Logs file sizes, symlink
 targets and explicit EOF/partial status. Does not follow final symlinks.
No boot image extraction beyond prefixes; no execution of sampled files.
Optional: py extract.py <dump.zip> (outputs boot_samples, partial suffix).
Existing diagnostics retained; replaces v7 module search.
No firmware or register writes; LEVEL=1 enforced; only temporary result
file is written. No expansion of memory ranges. /proc/liro children are
listed but not opened until their semantics are known.
Host ARM Clang/LLD compilation tested. Zig and actual camera not tested.
