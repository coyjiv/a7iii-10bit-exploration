10bit VBB Probe v1 - ILCE-7M3 4.04, experimental read-only /dev/mem polling.
Based on the previously executed live_capture_v1 (GPL license included).
Not a VBB patch or a pixel dump. No writes to /dev/mem, no instruction changes,
no reads through unverified pointers. The service helper still uploads a temporary
library to the service partition, and the child writes to verified tmpfs.
Captures 64 samples at nominal 1 second intervals (up to 80 seconds), each 2740 bytes.
Adds context prefix 0x641347A0..0x64134E83 and two previously read 256-byte windows
at 0x64193BE4 and 0x641DD280. Existing 304-byte context and resource samples remain.
Maximum trace 175424 bytes plus hex result ~351 kB; bounded below tmpfs size in
normal conditions, not a guarantee of free space. A partial trace is possible.
Install in windows alongside tools and .venv. Disconnect camera and run build.cmd.
After successful builds, use fully charged battery and spare SD card.
First test stock FHD 25p 50 Mbps; verify no previous AVC patch and no previous worker.
Record a short clip, connect USB, run arm.cmd, enter ARM, disconnect USB without
powering off. Observe live view for ~5 seconds, record ~15 seconds, stop, remain
in live view for ~5 seconds. Note approximate timing. After at least 85 seconds
from arm completion, reconnect and run collect.cmd. Send arm/collect ZIPs and
clip, plus timings. If hang/USB fault stop, don't repeatedly arm. Do not clear
until the trace is saved; clear refuses a partial trace. Power cycle loses trace.
A second run with existing profile13 patch is useful only after the stock trace
is reviewed and worker file cleared or camera restarted.
Offline: py analyze.py path_to_collect.zip --out vbb_analysis
Outputs samples.csv and changing_words.csv. Changing words and address-like
values are only candidates; no VBB descriptors, strides or pixel addresses
are established. Samples are not atomic; no proof of actual recording state.
Fixed addresses may be stale. Existing arm validation and reservation check retained.
