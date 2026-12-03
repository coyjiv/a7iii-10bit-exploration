10bit_input_origin v2 — Sony ILCE-7M3 4.04
Place folder in windows next to original tools and .venv. Build with build.cmd (Zig 0.13.0).
Run run.cmd only after successful build. Same original service loader, temporary library upload/delete.
LEVEL=1 /dev/mem O_RDONLY; no patch to camera RAM. The original probe is retained.
New scan checks the known context at 0x641347a0, then searches the same reserved RAM range for resource structures matching the 20 bytes of dimensions, normalized +2f and +36 source flags. At most 64 candidate structures (60 bytes each) are dumped. No candidate pointers are dereferenced. If context changed, the added search refuses. No MMIO access added. Candidate matches are not proof of a live source; no match is inconclusive. No pixel buffers are read by the new scan. Service transition may destroy active state.
Run once after recording FHD 25p 50 Mbps stock, then again with existing profile13 patch after recording same settings. Send both ZIP session folders. Restore the existing patch using its own restore.cmd when finished.
ARM Clang syntax and Python syntax checked; Zig build and hardware execution not tested here.
