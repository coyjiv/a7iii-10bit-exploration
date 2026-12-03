Sony ILCE-7M3 firmware 4.04 — YC IPC probe v2 (metadata only).
Extract this folder beside the existing tools/ and .venv/ folders, as with v1.
Run build.cmd (requires original pinned loader and Zig 0.13.0), then run.cmd.
Return the complete dump ZIP. No recording required; existing RAM patch can remain.
New output: YC IPC kernel module metadata v2, osal_uipc section addresses and
filtered /proc/kallsyms lines, followed by the original IPC pointer chain.
No physical reads outside the existing verified reservation, no handler calls,
no camera memory/register writes; only normal helper/result file operations.
If sysfs or kallsyms is absent or masked, report that limitation. This version
cannot read kernel module machine code directly or confirm input bit depth.
Offline compile checked using clang/LLD ARM target; production Zig build and
camera execution not tested here. Original loader hash check remains mandatory.
