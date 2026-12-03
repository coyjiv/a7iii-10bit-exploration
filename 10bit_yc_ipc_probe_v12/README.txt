Sony ILCE-7M3 4.04 — YC IPC probe v12 (read-only)
Place folder alongside existing tools/ and .venv/. Run build.cmd then run.cmd.
No recording required. Return entire dump ZIP.
Reads regular kernel image only: 0x00000..0x03fff and 0x10000..0x23fff.
Candidate image base 0x60108000 is not yet proven; nearby symbol labels retained.
Total kernel bytes 96 KiB, 32 KiB more than v11; existing IPC diagnostics retained.
No guessed kernel physical translation, kernel memory reads or register writes.
Existing verified av-cam read-only diagnostics retained. LEVEL=1 enforced.
Optional: py extract.py <dump.zip> (extracts both windows, validates lengths,
writes SHA-256 and candidate VA metadata; candidate VA is not proof).
Clang/LLD ARM build tested; Zig and camera execution not tested.
