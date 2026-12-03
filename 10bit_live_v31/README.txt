Sony A7 III 4.04 — v31 read-only live trace, based on live_capture_v1.
Build all modes with build.cmd in the usual workspace (Zig 0.13.0, pinned original loader).
First capture: profile13 only, YC and flag1 original. Use Full HD profile 13 as previously tested.
1. Run arm.cmd, type ARM. Check LIVE ARMED. Disconnect USB as for live_capture_v1.
2. Record a short clip during the 120-second capture window. Note recording start/stop relative to ARM.
3. After at least 130 seconds since ARM, reconnect and use collect.cmd. Save the archive.
4. Use clear.cmd only after collecting; it refuses unfinished traces. Then repeat with YC v30 and flag1 applied in that order (same settings/scene). Restore flag1 and YC only after collection.
No /dev/mem writes; worker closes inherited handles, detaches, lowers priority, samples at 0.5 s intervals, maximum 240 samples or 120 seconds. Only /tmp_network verified tmpfs is used for capture. Original v1 context/reservation/dimensions guard is retained, including equality of two resource copies at arm time; if it refuses, send the refusal rather than bypassing checks.
Offline: py analyze.py COLLECT_DUMP.zip --csv result.csv
Records include context, two resource copies, five additional YC copies, AVC/Imola bytes, YC and input builder instructions, sync stamps. Candidate offsets 0x36 and 0x3a are not established ISP bit depth. No pixel-buffer address is validated, no actual pixel data or instruction execution trace is collected. Sampling not atomic; time stamps are not a record-state indicator.
Clang/LLD ARM build checked locally; Zig/loader integration and camera execution not tested for v31. If worker disappears on USB disconnect, report partial trace. Stop on errors. Clear removes only a completed trace; reboot clears tmpfs but also RAM patches.
