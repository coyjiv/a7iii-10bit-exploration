Sony ILCE-7M3 firmware 4.04 - input depth trace v18 (read-only).
Extract beside the existing tools directory. Run build.cmd then run.cmd with camera idle.
Restore experimental flag1/fmt before this run. profile13 may remain applied.
No memory writes; uses the previous v17 identity and reservation guards.
Collects code at four historical input_image_bit_depth logging anchors, adjacent code,
log strings, Imola output-depth logging sites, YC producer code and candidate payloads.
Offsets are historical av-cam file offsets plus 0x635c6000: these are hypotheses until
runtime byte/PC-relative string cross-references are checked. A log-only read is NOT
an appropriate patch site. No claim of native 10-bit input.
Run python extract.py <dump.zip> to extract the v18 windows (optional).
Build requires existing pinned m3og.py loader and Zig 0.13.0, as in v17.
