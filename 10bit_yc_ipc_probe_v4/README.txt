Sony ILCE-7M3 firmware 4.04 — YC IPC probe v4.
Extract beside existing tools/ and .venv/. Run build.cmd, then run.cmd.
Return complete dump ZIP. No recording required.
Changes: /proc/osal/uipc and /proc/osal/minfo plus previous candidates;
stream each diagnostic in 4 KiB chunks, maximum 256 KiB per path.
Reports read errors and cap reached. No proc writes, new physical reads,
ioctls or callback calls. Existing v3 read-only checks retained.
Offline ARM Clang/LLD compile checked. Zig and camera execution untested.
Host loader may impose its own output limit; inspect returned log for truncation.
