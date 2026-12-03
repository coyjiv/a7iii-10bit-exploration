Sony A7 III 4.04 - v32 read-only HDMI state probe.

Why this test exists
The firmware has a separate HDMI driver (hdmi.ko), an InfraHdmi service and a
GET_OUTPUT_FORMAT message (0x8203). This is independent of the YC/flag1 path,
whose benefit was not observed. V32 does not claim that Sony's "definition"
field means bit depth; in this firmware it is used for HD/SD selection.

Safety
V32 performs no /dev/mem writes. It reads the HDMI driver's own proc/sysfs
diagnostics plus the already-established AVC/Imola/input structures. Missing
proc nodes are recorded as open failures. The usual firmware identity guards
remain. A reboot clears the RAM tmpfs result.

Build
  build.cmd

Concrete next test (same Full HD profile 13 and scene for all three runs)
1. HDMI disconnected: reboot, run run.cmd, type READONLY, keep the resulting
   camera_private/M3K2_*_dump folder as DISCONNECTED.
2. Connect an HDMI recorder/monitor that reports its input format. Reboot with
   the cable connected, wait for a stable image, run again; keep as HDMI_IDLE.
3. Reboot with HDMI connected, start internal recording, run while recording,
   then stop; keep as HDMI_RECORDING. Also photograph or record the external
   device's input-status screen (resolution, chroma and bit depth).
4. Compare the three m3og_result.txt files:
   py compare_hdmi.py DISCONNECTED\m3og_result.txt HDMI_IDLE\m3og_result.txt HDMI_RECORDING\m3og_result.txt

Success criterion
A native HDMI-depth lead requires both (a) a reproducible HDMI/VDF state field
that changes with the output mode and (b) the external receiver reporting a
10-bit signal. A 10-bit MP4 alone, AVC profile bytes, or extra decoded luma
levels do not satisfy this criterion. If the external receiver stays 8-bit
and no depth-bearing HDMI state changes, do not patch YC/flag1 again; the next
target is the VDF-to-HDMI payload/GET_OUTPUT_FORMAT response in libInfraHdmi.
