# Sony A7 III Internal 10-bit 4:2:2 Patch

Experimental RAM patches and reverse-engineering tools for the Sony A7 III (`ILCE-7M3`) running firmware **4.04**.

This project makes the camera record an internal H.264/AVC stream that is decoded as **10-bit 4:2:2 (`yuv422p10le`)**, instead of the stock internal 8-bit 4:2:0 stream.

Parts of this project are based on code from [ArcaneLantern/a7iii-open-gate-test](https://github.com/ArcaneLantern/a7iii-open-gate-test?utm_source=chatgpt.com). Many thanks to the original project and its contributors for providing the foundation for this research.

> [!WARNING]
> This is experimental software that modifies camera RAM.
>
> It was developed and tested on a Sony A7 III running firmware **4.04**. Do not use the documented addresses or patches on another firmware version without verifying them first.
>
> Experimental patches can crash the camera, corrupt recordings, produce `System Error`, or require battery removal to recover.

# Quick Start

The patches must be **built before they are applied**.

The configuration used to obtain the current 10-bit 4:2:2 result consists of:

```text
profile13
+ YC experimental v30
+ flag1
```

## 1. Build and apply profile13

Open:

```text
10bit_profile13
```

Build it:

```bat
build.cmd
```

Connect the camera through USB and apply it:

```bat
apply.cmd
```

Wait until the operation completes successfully.

Do not power-cycle the camera.

## 2. Build and apply the YC patch

Open:

```text
10bit_yc_experimental_v30
```

Build the required versions:

```bat
build.cmd restore
build.cmd preflight
build.cmd apply
```

Run the preflight check:

```bat
preflight.cmd
```

Continue only if it reports:

```text
YC PREFLIGHT PASS; no writes
```

Then apply the patch:

```bat
apply.cmd
```

## 3. Build and apply flag1

Open:

```text
10bit_input_experimental_v2_profile13
```

Build the patch using the build script included in that directory.

Then apply `flag1`:

```bat
flag1.cmd
```

At this point the active configuration is:

```text
profile13
+ YC v30
+ flag1
```

## 4. Record video

Disconnect USB.

Return the camera to normal shooting mode and record video normally.

The resulting internal recording should be reported approximately as:

```text
H.264 High 4:2:2
10-bit
yuv422p10le
1920x1080
~50 Mbit/s
```

You can check the file using FFprobe:

```bat
ffprobe -hide_banner VIDEO.MP4
```

Look for:

```text
yuv422p10le
```

Do not use file size as an indication that the patch is working. The camera still targets approximately the same AVC bitrate.

## 5. Restore the experimental input patches

After recording, reconnect USB.

Restore `flag1` using the `restore.cmd` supplied with:

```text
10bit_input_experimental_v2_profile13
```

Then restore YC:

```text
10bit_yc_experimental_v30\restore.cmd
```

The patches are RAM-resident. A complete power cycle/battery removal clears the tested RAM modifications.

---

# What This Project Achieved

The stock Sony A7 III records internal video as an 8-bit H.264 stream with 4:2:0 chroma subsampling.

During reverse engineering of the AVC configuration tables, an active recording profile was found whose parameters could be modified in RAM.

The important profile is referred to in this repository as:

```text
profile13
```

The active AVC table is located around:

```text
0x63E34568
```

The six relevant stock bytes at:

```text
0x63E3458D
```

were:

```text
64 29 01 00 05 07
```

The `10bit_profile13` patch changes them to:

```text
7A 2A 02 01 04 04
```

With this modification active, the camera successfully produces an internal AVC stream that FFmpeg/FFprobe identifies as:

```text
H.264 High 4:2:2
yuv422p10le
1920x1080
25 fps
~50 Mbit/s
```

The resulting MP4 files can be decoded normally.

This is not merely an MP4 container metadata modification. The AVC bitstream itself is decoded as a 10-bit 4:2:2 stream.

---

# Current Status

| Feature | Status |
|---|---|
| Internal H.264 10-bit output | Confirmed |
| Internal H.264 4:2:2 output | Confirmed |
| `yuv422p10le` decoding | Confirmed |
| ~50 Mbit/s recording | Working |
| Playable internal MP4 files | Working |
| Additional decoded luma levels | Observed |
| Native >8-bit precision before AVC encoding | **Not proven** |
| Native 10-bit ISP → encoder path | **Not proven** |
| Advantage from experimental YC patch | Not demonstrated |
| Advantage from `flag1` | Not demonstrated |
| Pre-encoder pixel packing | Not yet identified |

The most important limitation is the distinction between a **10-bit encoded stream** and a **native 10-bit source**.

The former has been demonstrated.

The latter has not yet been proven.

---

# Stock vs Patched Output

The stock camera output tested during development was:

```text
H.264
8-bit
4:2:0
1920x1080
~50 Mbit/s
```

The patched camera produced:

```text
H.264 High 4:2:2
10-bit
4:2:2
1920x1080
~50 Mbit/s
```

The bitrate remains approximately the same.

Consequently, the 10-bit 4:2:2 stream does not automatically provide more compression bandwidth. More pixel information has to fit within roughly the same AVC bitrate.

---

# Important Limitation: 10-bit Encoding Is Not Proof of Native 10-bit Input

This is the main unresolved issue.

The internal AVC encoder unquestionably generates a 10-bit 4:2:2 bitstream after the patch.

However, this does not automatically mean that the ISP is supplying ten bits of useful image precision.

There are at least two possible pipelines.

A native higher-precision path would look like:

```text
Sensor / ISP
    ↓
>8-bit pixel data
    ↓
10-bit AVC encoder
```

But the current result could also be:

```text
Sensor / ISP
    ↓
8-bit pixel data
    ↓
conversion / expansion / processing
    ↓
10-bit AVC encoder
```

Both can result in a valid:

```text
yuv422p10le
```

H.264 stream.

The project has not yet conclusively distinguished between these cases.

Therefore this repository does **not** currently claim that the Sony A7 III has been proven to provide native 10-bit image precision internally.

---

# Image-Level Results

Controlled recordings were produced with the stock configuration and several patched configurations.

Decoded 10-bit recordings contained substantially more distinct luma values than the decoded stock 8-bit recording.

However, this alone cannot prove native ten-bit precision.

AVC processing, interpolation, transforms, filtering and other processing stages can produce intermediate decoded values even if the encoder originally received only eight effective bits of image information.

Aggressive grading also did not reveal a convincing difference between the basic `profile13` output and the configuration containing the additional YC and `flag1` changes.

For this reason, the additional decoded levels are interesting evidence but are **not considered proof of native 10-bit ISP output**.

---

# profile13

`profile13` is currently the most important confirmed modification.

The patch changes the AVC configuration and causes the internal encoder to generate a valid 10-bit 4:2:2 stream.

The relevant modification is:

```text
Address:
0x63E3458D

Stock:
64 29 01 00 05 07

Patched:
7A 2A 02 01 04 04
```

This is sufficient to demonstrate that the camera's internal AVC encoding path is capable of producing a 10-bit 4:2:2 stream.

---

# Experimental Input Configuration

Further reverse engineering identified an image configuration builder around:

```text
0x636898D0
```

At approximately:

```text
0x63689904
```

the code reads:

```text
[r1 + 0x2F]
```

and eventually writes a derived value into the encoder/input configuration.

Another field is read around:

```text
0x63689918
```

from:

```text
[r1 + 0x36]
```

This value is mapped into another configuration field.

These discoveries led to the experimental YC and `flag1` modifications.

---

# flag1

The `flag1` experiment forces one of the input configuration values to `1`.

Live diagnostics showed a reproducible difference.

With `profile13` alone, the observed context bit-depth state alternated between `0` and `1`.

With:

```text
profile13
+ YC
+ flag1
```

the observed context bit-depth field remained:

```text
1
```

throughout the live capture.

This demonstrates that the experimental patch changes encoder-side/input-side configuration state.

It does **not** demonstrate that the pixel data itself contains ten effective bits.

---

# YC Experimental Patch

The YC configuration producer was traced to code around:

```text
0x63922C7C
```

The structure involved is approximately 60 bytes long.

Several identical copies of its configuration data were found, including a dynamic YC configuration area.

The experimental v30 patch modifies code around:

```text
0x63922D80
```

and forces the candidate field:

```text
YC + 0x36 = 1
```

The modification was successfully:

```text
preflight checked
applied
verified by readback
used while recording
restored
```

The camera continued to produce valid 10-bit 4:2:2 AVC recordings.

However, no convincing image-quality advantage from this field has yet been demonstrated.

Its exact semantic meaning is therefore still under investigation.

---

# Why YC and flag1 Are Still Included

The additional patches are useful because they modify the input-side state associated with the encoder configuration.

They may be relevant to eventually enabling a true higher-bit-depth path.

However, the currently available recordings do not demonstrate that:

```text
profile13 + YC + flag1
```

contains more native image information than:

```text
profile13
```

For that reason, they should currently be considered experimental input-path modifications.

---

# Imola Experiment

Another working AVC configuration was also investigated.

The AVC configuration included:

```text
7A 2A 02 01 04 06
```

together with an Imola table modification.

This experiment provided additional evidence that the internal codec path can generate 10-bit output.

It is not required to understand the basic `profile13` result and should not be confused with the current configuration described in the Quick Start.

---

# Dangerous Input Format Experiment

One experimental input-format setting referred to during development as:

```text
fmt3
```

caused:

```text
System Error
```

when recording was started.

The recording was corrupted and the camera required recovery by removing power.

This configuration should not be treated as a working higher-bit-depth mode.

Do not repeat it without understanding the corresponding firmware path.

---

# RAM-Only Modifications

The patches developed here modify camera RAM.

They are not intended to flash modified firmware permanently.

The patches contain checks intended to prevent modification when the expected firmware state is not present.

Depending on the experiment, these include:

- firmware identification;
- original-byte verification;
- AVC table verification;
- expected configuration-state checks;
- RAM readback after modification;
- restore modes;
- refusal to patch unknown states.

Do not remove these checks merely to force a patch to execute.

A failed guard normally means that an assumption made by the patch is no longer valid.

---

# Live Diagnostics

An important problem encountered during reverse engineering was that entering the USB/service environment can freeze or alter parts of the normal video pipeline.

For this reason, static memory dumps are insufficient for identifying active video buffers.

A live-worker system was developed instead.

The general process is:

```text
arm worker
    ↓
leave service/USB state
    ↓
normal camera operation
    ↓
worker samples RAM
    ↓
record video
    ↓
return to service mode
    ↓
collect results
```

This approach successfully produced hundreds of live configuration observations while the normal camera pipeline was operating.

It is now also being used for the investigation of pre-encoder pixel buffers.

---

# DMM Investigation

Several DMM allocations were investigated while searching for the video surfaces used by the encoder.

Candidates included allocations around:

```text
0x11768000
0x11968000
0x11B68000
```

with sizes around:

```text
0x00200000
```

Other Full-HD-sized surfaces were also found.

However, static service-mode reads showed that several promising buffers remained unchanged.

Further live scanning also demonstrated that matching a buffer by size is not sufficient to establish that it contains the active video frame.

For this reason, the project is no longer relying on repeatedly scanning DMM allocations based only on expected frame sizes.

---

# Current Reverse-Engineering Direction

The current objective is to trace the video frame from the **consumer side**.

Instead of guessing which memory allocation contains a frame, the goal is to identify the descriptor passed directly to the hardware AVC encoder.

The expected path is approximately:

```text
Sensor
  ↓
ISP
  ↓
YC / video producer
  ↓
pixel buffers
  ↓
frame descriptor
  ↓
av-cam / IPC
  ↓
codec_drv / liro
  ↓
hardware AVC encoder
```

The next major task is to determine the exact frame descriptor.

The required fields include:

```text
Y physical address
Cb/Cr physical address
stride
plane dimensions
pixel format
packing
buffer ownership
frame/ring index
```

Once this structure is known, the existing live-worker can capture the exact buffers being consumed by the AVC encoder.

This avoids guessing addresses from DMM allocation sizes.

---

# What Would Prove Native 10-bit Input?

The proof standard for this project is deliberately stricter than:

```text
FFprobe reports 10-bit
```

The actual pre-encoder pixel representation must be identified.

For example, if the encoder receives pixels stored in a 16-bit container, the packing must first be established.

A representation containing values in the lower bits is not automatically native ten-bit data.

The project must distinguish something equivalent to an expanded eight-bit representation:

```text
abcdefgh00
```

from actual additional source precision:

```text
abcdefghij
```

The exact interpretation depends on the real pixel format.

Filtering, scaling or conversion performed before the encoder could also generate non-zero intermediate bits from an eight-bit source.

Therefore:

**Non-zero low bits alone are not proof of native 10-bit video.**

The packing and origin of the pixels must be established first.

---

# Remaining Problems

The largest unresolved problem is the effective bit depth of the signal before AVC encoding.

The following still need to be determined:

1. The exact frame descriptor passed to the hardware AVC encoder.
2. Physical addresses of the active Y and chroma planes.
3. Stride and plane dimensions.
4. Exact pixel packing.
5. Which component produces those buffers.
6. Whether the additional two bits exist before codec processing.
7. Whether YC and `flag1` affect actual pixel precision.
8. Whether the same behavior works reliably in other recording modes, resolutions and frame rates.

The final native-bit-depth experiment must capture the actual encoder input buffers while the camera is recording.

Changing illumination in front of the lens can then be used to establish that the captured memory really belongs to the live image path.

The same capture can then be compared between the stock configuration and patched configurations.

---

# What Is Already Proven

The project does not need to rediscover whether the A7 III's internal AVC hardware can generate a 10-bit 4:2:2 bitstream.

It can.

The demonstrated result is:

```text
Sony A7 III
Firmware 4.04

Internal recording
H.264/AVC
High 4:2:2
10-bit
4:2:2
1920x1080
approximately 50 Mbit/s
```

The remaining research question is more specific:

> **Do the additional two bits contain native image information from the ISP before AVC encoding?**

That has not yet been proven.

---

# Recovery

If an experimental patch causes a camera error:

1. Stop the experiment.
2. Turn the camera off.
3. Remove the battery.
4. Wait briefly.
5. Reinsert the battery.
6. Boot the camera without applying the problematic patch.

Because the tested modifications are RAM-resident, complete power removal clears the patched state.

Do not automatically retry a configuration that produced `System Error`.

---

# Research Logging

When adding an experiment, preserve:

```text
firmware version
original bytes
patched bytes
addresses
expected state
exact command used
session/dump identifier
result
failure mode
restore result
next hypothesis
```

For pixel-memory experiments also record:

```text
physical address
virtual address if known
allocation owner
buffer size
stride
plane layout
packing
liveness
bit-plane statistics
recording configuration
```

Failed hypotheses should also remain in the research log. This prevents inactive buffers and disproven configuration fields from being investigated repeatedly.

---

# Disclaimer

This repository documents experimental reverse engineering performed on personally owned camera hardware.

No warranty is provided.

The patches may crash the camera, corrupt recordings, or behave differently on another firmware revision.

Use at your own risk.

The current result should be described precisely as:

**Internal 10-bit 4:2:2 AVC recording has been achieved on the Sony A7 III. Native >8-bit precision from the ISP has not yet been proven.**
