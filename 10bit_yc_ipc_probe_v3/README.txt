Sony ILCE-7M3 firmware 4.04 — YC IPC probe v3.
Extract beside existing tools/ and .venv/. Run build.cmd, then run.cmd.
Return complete dump ZIP. No recording required.
New section: YC IPC proc discovery v3. Lists /proc and candidate IPC directories,
reads nine explicitly named candidate diagnostic paths, max 16 KiB per path.
Paths are hypotheses, not confirmed interfaces. Errors and truncation reported.
No proc writes, ioctls, new physical reads, or callback calls. Existing v2
read-only checks, loader hash guard and module metadata retained.
Offline ARM Clang/LLD compile checked. Zig build and camera execution untested.
