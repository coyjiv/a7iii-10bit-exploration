Sony ILCE-7M3 4.04 — DMM / YC IPC probe v15 (read-only)
Place folder alongside existing tools/ and .venv/. Run build.cmd then run.cmd.
Return whole dump ZIP. Keep existing movie mode. First capture at idle; if the
existing loader permits capture while recording, also capture in recording mode.
Do not force recording during service mode. Report which state was captured.
Reads seven confirmed /proc/udm diagnostics with individual caps totaling 576 KiB.
Existing guarded DFE/AVC snapshots retained. Previously extracted DMM binaries
not copied again. No device IOCTLs, arbitrary memory reads or depth writes added.
LEVEL=1 mandatory. Only diagnostic output is written. Some interfaces may be
unreadable or truncated. Existing loader may not support active recording.
Optional: py extract.py <dump.zip> --out v15_extracted
Parser reports per-interface status and candidate video-related lines; these are
not proof of buffer ownership, layout or actual bit depth.
ARM Clang/LLD compile tested; Zig and camera execution not tested.
