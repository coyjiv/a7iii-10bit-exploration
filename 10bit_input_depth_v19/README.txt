Sony ILCE-7M3 4.04 - v19 parent caller trace, read-only.
Extract beside tools directory. Restore flag1/fmt; profile13 may remain active. Camera idle. Run build.cmd then run.cmd. Send resulting dump.
Scans confirmed av-cam RAM for direct Thumb BL/B.W and aligned pointer references to 0x6368b7f4 and 0x6368bda8. Reports up to 24 candidate contexts of 0x300 bytes each. Candidate references require instruction boundary validation. No camera RAM writes. Does not establish ISP pixel format or change bit depth.
Existing pinned loader and Zig 0.13.0 required for build.cmd.
