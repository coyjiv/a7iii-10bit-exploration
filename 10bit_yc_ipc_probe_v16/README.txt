Sony ILCE-7M3 4.04 — YC/DMM pixel probe v16 (read-only)
Place folder alongside existing tools/ and .venv/. Run build.cmd then run.cmd.
Return whole dump ZIP (m3og_result.txt is essential). Keep the Full HD mode
used for v15 and the same patch state. Point camera at an evenly lit gradient
or detailed scene. Report scene and whether recording or idle. If practical,
repeat with a different scene; do not force recording in service mode.

New: re-read /proc/iomem, dmm_extents and dmm_units before and after each
sample. Only the known 48 MiB DMM pool and its 10 exact 2,073,600-byte
children are considered. Grade 2 = matching open allocated unit, grade 1 =
occupied extent (non-free relation) without a matching visible unit; other
entries refused. Up to two candidates, three 8 KiB windows (start, quarter,
center), two rounds separated by requested 150 ms. Up to 96 KiB binary data.
Scan aligned words in confirmed av-cam reservation for candidate base and
arithmetic +0x60000000 alias (possible references, not proof). No pointer
chasing. DFE/AVC snapshots retained. DMM metadata output caps reduced.

No camera memory/register writes; output file only. All reads are bounded;
exact firmware identity and live allocation checks required. DMM state can
change between checks, and DMA may not produce coherent snapshots. The
candidate buffers may be display or processing surfaces, not encoder input.
This is not a depth-switching patch. No proof of useful 10-bit signal yet.

Optional: py extract.py <dump.zip> --out v16_extracted
Extracts complete ordered sample blocks and SHA-256, reports byte change,
8-bit, 16-bit and two packed-10 hypotheses, correlations and bit patterns.
Metrics cannot establish meaningful source precision or buffer ownership.
ARM Clang/LLD compilation and guard parser tested against v15 dump; Zig
and on-camera execution not tested. Source bundle uses existing loader.
