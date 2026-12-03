Sony ILCE-7M3 4.04 — YC IPC probe v6 (read-only)
Place this folder alongside existing tools/ and .venv/ directories.
Run build.cmd then run.cmd. No recording needed. Return complete dump ZIP.
Optional: py extract.py <dump.zip>
Reads /usr/lib/libosal_uipc.so using O_RDONLY and pread, up to 128 KiB.
Only an actual EOF produces the completion marker. The extractor verifies
contiguous offsets, exact byte count, ELF identity and segment bounds.
Replaces the four v5 ELF slices; existing diagnostics retained.
No firmware, register or /dev/mem writes; LEVEL=1 enforced. Existing temporary
result-file writes are retained. No expansion of memory ranges.
