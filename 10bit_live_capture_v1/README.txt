10bit_live_capture_v1 - experimental live RAM sampling for ILCE-7M3 firmware 4.04
Derived from the OpenGate K2 v13 helper and the previous preflight module.
Source under the upstream GPL license (LICENSE included).

This is NOT an inline hook, not a 10-bit input patch and not a pixel dump.
No writes to /dev/mem, no firmware-code patch, no arbitrary pointer dereference.
The ARM variant starts one bounded Linux child with raw syscalls, closes inherited
service descriptors, detaches, samples fixed addresses through an existing read-only
/dev/mem descriptor and writes to a verified tmpfs using openat. It exits after
at most 360 samples or about 90 seconds, unless a kernel syscall stalls. The
service library itself is still temporarily uploaded to the service partition
by the original loader. No additional intentional flash writes from the helper.
The worker is new/unvalidated on hardware; the service process may kill it, or
/tmp_network may be reset upon leaving service mode. If so, stop and report it.

Install this folder in the project's windows directory, next to tools and .venv.
With camera disconnected, run build.cmd. All three Zig builds and simulated
loader runs must succeed; build_ok.txt is created only afterward.

FIRST TEST: stock FHD 25p 50 Mbps, no 10-bit patch, use a spare card and full battery.
If a previous 10-bit patch is active, restore with its own restore.cmd or cold
reset, and verify stock using the earlier read-only module. Record a short stock
FHD clip once, stop, connect USB in Mass Storage mode, then run arm.cmd (ARM).
On successful completion of the USB session, disconnect the cable without
powering the camera off, switch to video and record for 15-20 seconds promptly.
Do not change mode or power during capture. Note roughly when recording started.
Wait about 90 seconds from the end of the arm session, then reconnect and run
collect.cmd (COLLECT). Send ZIPs of both arm and collect session folders and MP4.
Do not run clear.cmd until the collect archive is saved and verified on the PC.
If capture is partial or missing, send the logs; do not repeatedly arm it.
If camera hangs or USB fails, stop the experiment; recovery is not guaranteed.
If camera is responsive, stop recording before disconnecting power.

clear.cmd (CLEAR) deletes only the completed worker file on verified tmpfs; refuses
partial captures (worker may still be alive). Power cycle loses the tmpfs trace.
After successful first test and clear, repeat with existing 10bit_profile13 patch.

The file is /tmp_network/10bit_live_capture_v1.bin. No fallback to /tmp or flash.
The sampler refuses unknown firmware identity, reservation, non-FHD context,
wrong AVC table entry/bytes, mismatching initial resource copies, or an old file.
Fixed addresses were observed before; may be stale during recording. Each sample
contains read-success mask, monotonic timestamp, sync values before/after,
304-byte context, two 60-byte candidates and six profile bytes. 250 ms nominal.
Samples are not atomic and stamps may change in live view without recording.
No direct function-call interception or actual pixel-buffer read is implemented.
Collect emits the binary in hex in m3og_result.txt. Analyze on the PC:
  py analyze.py path_to_collect.zip --csv capture.csv
A partial trace is explicitly distinguished from a complete trace.
Footer reasons: 0 normal; 1 descriptor cleanup failed; 2 setsid failed;
3 priority setup failed; 4 clock failed; 5 file write failed; 6 memory read failed;
7 sleep interrupted. A missing footer can also mean process killed or partial write.

Offline verification: all three ARM shared libraries compiled and linked with Clang
(no dynamic imports); Python syntax and synthetic full/partial/corrupt trace tests
passed. Zig compilation and execution on camera not tested by the author.
