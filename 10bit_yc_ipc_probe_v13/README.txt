Sony ILCE-7M3 4.04 — YC IPC probe v13 (read-only)
Place folder alongside existing tools/ and .venv/. Run build.cmd then run.cmd.
Return entire dump ZIP. Use the same movie mode as previous tests.
Changes: native /dev/kmem read-only attempt, guarded by exact UIPC section
addresses; bounded queue slot/descriptor reads and candidate callback code.
No guessed kernel physical translation, no device creation, no page-table walk,
no callback execution. If kmem is missing or refuses a read, stop that branch.
Enables previous input_probe and input_origin reservation scans, captures
candidate YC dynamic table and producer code, retains DFE and AVC diagnostics.
Replaces repeated kernel-image dumps with vmallocinfo/zoneinfo (64 KiB each).
LEVEL=1 mandatory. No camera memory writes. Only diagnostic output file is written.
Optional: py extract.py <dump.zip> [summary.json].
The probe does NOT identify or dump a proven live pixel buffer yet. Candidate
fields and callback offsets require verification; this cannot by itself prove
actual 10-bit pixel precision. If there is no active encoder, context scan may
find no matches. Never start recording during an untested service-mode loader.
Clang/LLD ARM compile tested; Zig, loader and camera execution untested here.
