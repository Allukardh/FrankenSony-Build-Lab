# AirPlay validated history

This is a concise chronology of the conclusions promoted from the 03/04/05/current ChatGPT work and useful Cherry/DeepSeek evidence that survived independent review. It is not a transcript archive.

## Phase 1 — Classic transport investigation

Initial work established a reproducible ARMv6/soft-float Shairport Sync 5.5.1 Classic build and iterated on session/discovery behavior.

Investigated items included candidate connections, play-lock timing and TinySVCMDNS QU/unicast behavior. Those changes improved observability but did not explain the decisive stall.

The real Classic session stall occurred on requests containing `Apple-Challenge`.

## Phase 2 — TEST5 protocol breakthrough

The Frank runs an old Linux 2.6.35 environment. The mbedTLS 3.6.6 entropy path used by the build did not behave correctly for this target. Explicitly configuring:

```c
#define MBEDTLS_PLATFORM_DEV_RANDOM "/dev/urandom"
```

allowed Apple-Challenge handling to complete.

TEST5 then passed the real product-level transport checks available at that stage:

- connect and play;
- pause/resume;
- seek/track navigation;
- disconnect/reconnect;
- sustained session without the former spontaneous failures.

Result: Classic transport/session-control historical PASS. Signal integrity and timing were not independently verified; see [correctness audit](../worklog/2026-12-03-audit-omni-and-airplay-signal-integrity.md).

## Phase 3 — EffectSound PCM reverse and feeder work

Reverse engineering of RM/SCC/EffectSound/AudMix established a real software PCM path into the Sony DSP. Important facts included:

- EffectSound sinks `snk_AudMixSnd_0..7`;
- 0x20000-byte ring;
- raw control selectors and WP behavior;
- stereo signed S16 big-endian PCM on that path;
- stable refill/wrap behavior in the mature v3 probe line.

This work was valuable because it proved end-to-end PCM injection and exposed clock behavior. It remains part of the lab toolbox.

## Phase 4 — 44.1 kHz clock correction

Runtime measurement showed that merely declaring 44.1 kHz in a descriptor did not change the effective consumption clock; the standalone path continued around 48 kframes/s.

Static reverse identified Sony's official `SE_DEFAULT_FS` selector. Runtime application of the 44.1 value changed measured consumption to approximately 44.1 kframes/s.

Result: native 44.1 kHz support proved; “Frank is always 48 kHz” superseded.

## Phase 5 — TEST6.1 kills EffectSound as product backend

TEST6.1 combined AirPlay PCM with the corrected native 44.1 clock on the EffectSound route.

Physical result:

- output was not consistently clean/native-quality;
- playback behavior degraded;
- more importantly, the Sony SOUND EFFECT/SOUND MODE behavior and speaker distribution did not match a normal Frank source.

The golden comparison — iPhone -> LG OLED C2 AirPlay -> ARC/optical -> Frank — sounded clean and used the normal Sony speaker-processing behavior.

Result: EffectSound remains LAB VALIDATED but is SUPERSEDED for product AirPlay.

## Phase 6 — return to native AudioIn/MPC

Because product behavior required the Sony source pipeline, the project returned to `liblp.so`, `bdpprog` and `bdpdrv.ko` rather than continuing to polish a late auxiliary injection path.

Static reverse mapped:

- `CLpAudioInMediaManager`;
- `CLpAudioInMpcWrapper`;
- MPC lifecycle/state requirements;
- LPCM and stereo enums;
- sample-rate mapping;
- AudioIn stream metadata;
- Sony SOUND EFFECT orchestration and post-processing blocks.

## Phase 7 — PARTY discovery

The key discovery was that Sony already has a native software/network AudioIn producer: **PARTY**.

Cross-binary evidence established:

- `PB_MEDIA_AUDIO_PARTY = 29`;
- PARTY is one of the generic AudioIn input types alongside physical AudioIn and USB;
- PARTY listener path uses a software receive buffer;
- frames are 4 bytes each = 16-bit left + 16-bit right;
- 44.1 kHz is an official PARTY sample rate;
- `pb_start_media_playback()` routes PARTY into common AudioIn playback;
- `pb_start_audio_in_playback()` describes PARTY as LPCM/stereo/16-bit;
- `CLpAudioInMediaManager::mrSwitchAudioInput()` deliberately returns success for PARTY without selecting a physical input.

Result: static architecture gate PASS for PARTY as native software AudioIn ingress.

## Phase 8 — XIF client boundary

`libX2.so` was reverse-engineered as the natural standalone client boundary to the running Sony owner process.

Its static registry contains `Party`, `Playback`, `Info` and `Event`. The planned backend can therefore request Sony operations without reimplementing/duplicating the internal playback manager.

Important rootfs correction made before runtime:

```text
correct: /usr/local/lib/libX2.so
wrong/superseded: /usr/lib/libX2.so
```

## Phase 9 — source isolation policy

Firmware routing proved:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

Product decision: AirPlay belongs to AUDIO only, with no automatic source switching.

## Phase 10 — Gate A handoff ready

A lifecycle-capable XIF probe was first built and audited, but before physical execution the project tightened the safety boundary further: Gate A uses a separate binary that physically contains only the read-only `Info::info_function_of_syscon_get()` path.

The final operator package was rebuilt with a status-only, self-contained runbook and independently audited. Accepted identity:

```text
GitHub Actions run 34677160780
artifact 10292054197
ZIP SHA256 1f1db7418799c31a5020320876048c8a15397cd187d137f31e8bed95a62d2f9e
ELF SHA256 071911a7385a3e894357bcf21df5d48e9dcd278a87c9adedbbf933825eff2c7c
Drive file ID 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

Runtime Gate A has not yet begun. The next physical discriminant is the same read-only probe on TV (expected FunctionStatus 4) and then on AUDIO (expected FunctionStatus 9).

See `docs/CANONICAL_STATE.md` for the exact continuation.
