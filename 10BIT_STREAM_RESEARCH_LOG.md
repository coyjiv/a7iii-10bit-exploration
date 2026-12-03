# A7 III native 10-bit stream research log

## Goal and proof standard

Obtain and confirm a native stream with more than 8 effective bits before the
internal encoder. A 10-bit AVC/MP4 declaration, profile bytes, or a 10-bit
container alone is not proof. Acceptable evidence must come from actual live
stream/pixel memory and show a reproducible packing or level signature that
cannot be produced by an 8-bit source padded into a wider word.

## 2026-11-28 — recovered project state

- The referenced ChatGPT conversation contained only the instruction to keep
  iterating; it contained no preserved test results.
- Repository was on `main`, with the research kits and camera dumps untracked.
- Latest existing probes were v33 (`10bit_dmm_pixels_v33`) and v34
  (`10bit_dmm_layout_v34`).
- v33 analysis of sessions `165857Z`, `170131Z`, and `170234Z` found no
  complete pixel samples.
- `165857Z` was a stock dump and did not run the v33 sampler.
- `170131Z` ran v33 but refused with `parent pool not uniquely found`.
- `170234Z` was v34 and successfully dumped the current DMM layout.

## DMM finding from v34

The old v33 guard assumed a pool at physical `0x1d000000`, ten buffers of
`0x001fa400` bytes, and a parent size of `0x03000000`. That exact layout was
not present in the live v34 DMM tables, so v33 could never sample it in this
state.

The v34 tables instead showed three currently open, allocated units that are
plausible pre-encoder stream buffers:

- unit type: `0x34a`
- extent type: `0x48c`
- physical addresses: `0x11768000`, `0x11968000`, `0x11b68000`
- size: `0x00200000` each
- parent extent: id `0004`, base `0x10000000`, size `0x04000000`, type `0x1d`
- all three units had status `2`, alloc `1`, open `1`, and matching non-null
  relation/extent records

Hypothesis: these three 2 MiB buffers are live 1920×1080-class input/luma
surfaces. Their exact 2 MiB size and triple buffering make them a stronger
candidate than inactive repeated extents whose relation was `ffffffff`.

## v35 implementation

Created `10bit_dmm_stream_v35` from v33 and changed only the guarded DMM target:

- exact parent and child identities above are required;
- exact open unit type `0x34a` is required;
- the DMM tables are re-read before and after every bounded 8 KiB read;
- `/dev/mem` is read-only; no camera RAM writes are performed by this probe;
- two candidate buffers are sampled at three offsets, twice, with a 150 ms gap;
- the slow reserved-range reference scan was removed because direct DMM samples
  are the required evidence and the scan risks exceeding the service timeout.

The first v35 build succeeded: 39,536-byte ARM ELF, SHA-256
`53e76a51307d314770ee90eaf622b78d856f6aca948e8b688eb2deb6c64e0367`.

## v35 run 1 — `M3K2_20261128T170650Z_dump`

Result: technical failure before result retrieval.

- Camera switched from mass storage (`054c:0c02`) to Sony service mode
  (`054c:0336`) and authenticated.
- Firmware 4.04 known-answer check passed.
- The v35 library upload began, but the service write produced no answer within
  about 5 seconds. A stale sequence-14 reply was then seen while cleanup
  expected sequence 15.
- The result file was not retrieved. The camera returned to mass storage after
  the stop request.
- Likely cause: the module took longer than the service command timeout. The
  inherited reference scan traversed a large reserved range after sampling.
  This run is not evidence for or against stream bit depth.

Action: disabled the reference scan. That made `v16_refs` unused; the strict
`-Werror` build then correctly failed until it was marked unused.

## v35 build 2

After the timeout fix and compiler cleanup, the build succeeded:

- ARM ELF size: 37,996 bytes
- SHA-256: `fef639b6d496028b39720f745cc4dc214eda41e3f31202adcab43ee8f4a2a405`
- offline command simulation selected the correct v35 library

## v35 run 2 — `M3K2_20261128T170832Z_dump`

Result: USB mode-switch technical failure before library upload.

- Camera was visible and healthy in mass storage as `ILCE-7M3`, status `OK`.
- The first mode-switch exchange ended early with `GenericUsbException`.
- The camera did not enumerate as the service device within the loader's fixed
  5-second window and remained present as mass storage.
- No library was uploaded and no bit-depth observation was made.

Current state after the failure: Windows still reports the camera as
`USB\\VID_054C&PID_0C02`, status `OK`. The next attempt should retry the
service-mode transition; if the same failure repeats, inspect/reset only the
USB connection state before changing the memory probe.

## v35 run 3 — `M3K2_20261128T170938Z_dump`

Result: repeated USB transport failure, still before library upload.

- Windows enumerated the camera as mass storage (`054c:0c02`).
- The loader timed out on the initial mass-storage reset/response path in
  `libusb0` (`_usb_reap_async timeout error`).
- This is earlier than run 2: no service-mode request completed, no v35 code
  reached the camera, and no result file can exist.
- Because the same transport fault now repeated while PnP still says `OK`, the
  next action is to restart the exact Windows USB device instance, then retry
  the unchanged v35 probe. Changing memory addresses would not address this
  failure.

## Windows USB restart and v35 run 4 — `M3K2_20261128T171008Z_dump`

- Restarted exactly `USB\\VID_054C&PID_0C02\\CA7F603C0367` with Windows PnP.
  Windows reported success and the camera remained status `OK`.
- The next loader run completed mass-storage identification and issued the
  service-mode transition. The authentication exchange ended early, which the
  loader already treats as a possible re-enumeration boundary.
- At the end of the fixed 5-second poll, no Sony USB instance was visible. A
  later PnP check showed the camera had returned as mass storage, not service.
- Still no v35 library upload and no bit-depth observation.

Technical adjustment: extended the passive service-device enumeration poll
from 5 to 15 seconds. This sends no extra command; it only accommodates slow
Windows teardown/driver binding after the recent failed sessions. The probe
and its memory guards remain unchanged.

## v35 run 5 — `M3K2_20261128T171111Z_dump`

Result: service transport recovered; stopped by stale-library identity guard.

- Camera switched cleanly to service mode, authenticated, mounted the work
  area, and passed the firmware 4.04 known-answer check.
- The service partition still contained a 39,536-byte `libJit.so` from v35 run
  1. The current build correctly refused to delete it because its hash was not
  in the newly generated kit's single-build allowlist.
- That exact old v35 hash is recorded above and was produced locally in this
  session. Add that one SHA-256 to the cleanup allowlist; do not weaken the
  foreign-library guard or accept by size alone.

## v35 run 6 — `M3K2_20261128T171202Z_dump`

Result: first complete direct DMM samples; candidate buffers are static during
the service session, so no native 10-bit proof yet.

- Service transition, authentication, firmware check, cleanup, upload, result
  retrieval, deletion, unmount, and return to mass storage all completed.
- The stale first-build library was deleted only after its exact recorded
  SHA-256 was added to the allowlist.
- Result size: 399,027 bytes; identity checks passed; stock table state.
- Three exact DMM candidates were present and validated:
  `0x11768000`, `0x11968000`, `0x11b68000`; each 2 MiB, grade 2, open unit
  type `0x34a`.
- The first two buffers were sampled at offsets `0`, `0x7e900`, and
  `0xfd200`, twice with a 150 ms interval.
- Every corresponding 8 KiB sample changed by 0 of 8192 bytes.
- Some regions are structured/nonzero and one region is all zero, but static
  data cannot establish an active image stream or its effective precision.
- The analyzer's low-bit percentages are therefore descriptive only. They are
  not evidence of 10-bit pixels because the packing and liveness are unproven.

Next hypothesis: service mode freezes these otherwise relevant buffers. First
compare the same physical buffers across a second independent service session.
If they remain identical, move the sampler into the existing arm/disconnect/
record/collect worker pattern so reads occur while the normal video pipeline
is running without USB service mode.

