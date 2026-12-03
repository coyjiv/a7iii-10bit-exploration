Sony ILCE-7M3 4.04 - v21 input source trace, read-only.
Extract beside tools directory. Restore flag1/fmt; profile13 may remain active. Camera idle. Run build.cmd then run.cmd. Send dump.
Verified v20 caller entries 0x636af830 and 0x63c641da. Search their references; dump candidate producer 0x63c48e60 and preceding context, plus sibling 0x63693938. The call at 0x63c641e8 receives SP+8; wrapper receives SP+12. The candidate byte is SP+0x42 (producer output +0x3a). No claim that producer writes it until disassembly verifies.
Kind 1 direct Thumb branch, kind 2 aligned absolute pointer, kind 3 slot-relative pointer candidate. No camera RAM writes; no ISP format changes. Requires existing pinned loader and Zig 0.13.0.
