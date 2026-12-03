Sony ILCE-7M3 4.04 — YC IPC probe v5 (read-only)
Place this folder alongside the existing tools/ and .venv/ directories.
Run build.cmd, then run.cmd, as for v4. No recording needed.
Return the complete dump ZIP. Optional: py extract.py <dump.zip>

Reads original files /usr/lib/libObj.so and /usr/lib/libMWF.so with O_RDONLY.
ELF ARM32 little-endian check before each slice. Four slices:
libObj header 0x0..0xfff; callback region 0x7f0000..0x7f7fff
libMWF header 0x0..0xfff; callback region 0x1a000..0x21fff
Offsets are file offsets inferred from v4's offset-zero executable mappings.
Headers permit subsequent ELF program-header verification. Not full libraries:
/tmp_network is only 1 MiB; existing loader retrieves m3og_result.txt.
Existing v4 diagnostics retained; slices emitted first (roughly 160 KiB text).
No firmware, register, or /dev/mem writes; LEVEL=1 enforced. Result text is
written using the existing temporary-file mechanism. Do not expand memory ranges.
Build verified with ARM Clang/LLD; Zig 0.13.0 and camera execution not tested here.
