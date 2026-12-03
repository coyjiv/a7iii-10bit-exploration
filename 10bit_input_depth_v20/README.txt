Sony ILCE-7M3 4.04 - v20 wrapper reference trace, read-only.
Extract beside tools directory. Restore flag1/fmt; profile13 may remain active. Camera idle. Run build.cmd then run.cmd. Send dump.
Targets 0x63c4724c and 0x63c47074, verified wrapper entries from v19. Kind 1 direct Thumb branch, kind 2 aligned absolute pointer, kind 3 slot-relative pointer candidate. Kind 3 may be unrelated data. No camera RAM writes; no ISP format changes. Requires existing pinned loader and Zig 0.13.0.
