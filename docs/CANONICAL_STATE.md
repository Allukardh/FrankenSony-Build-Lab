# Frank — canonical current state

**Canonical scope:** AirPlay work validated under the current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed device state:** custom M16.R.0260 (**LEGACY-UNAUDITED** as a firmware implementation).  
**Static audio reverse baseline:** exact M16.R.0257 binaries/modules, with runtime checks where already performed.  
**Current priority:** AirPlay Classic product-quality integration through the native Sony audio path.

> This file is the restart point. If a new chat/session has only this repository, continue from here rather than rebuilding history from archived chats.

## 1. What is already closed

### AirPlay Classic transport — PASS

**[RUNTIME✓] [PHYSICAL✓]** Shairport Sync 5.5.1 Classic transport is stable on the Frank.

Validated behavior:

- discovery/session establishment works;
- Apple-Challenge works;
- music plays;
- pause/resume works;
- seek/track navigation works;
- disconnect/reconnect works;
- no spontaneous disconnect problem was observed in the accepted TEST5 run.

The decisive platform fix was forcing mbedTLS entropy to `/dev/urandom` on the Frank's old Linux environment. Do not reopen mDNS QU, TLS/PIN, Apple-Challenge or play-lock hypotheses without new evidence.

Frozen accepted TEST5 Shairport artifact:

```text
SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
```

Frozen test configuration:

```text
SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

### 44.1 kHz support — PASS

**[FIRMWARE✓] [RUNTIME✓]** The Sony audio stack supports native 44.1 kHz. `SE_DEFAULT_FS` on MainDisp uses selector `0x00200152`; value `4` selects 44.1 kHz and value `5` selects 48 kHz. Runtime clock probing confirmed approximately 44.1 kframes/s after the official 44.1 selection.

Therefore, do not explain AirPlay quality problems by the obsolete claim that the Frank is internally locked to 48 kHz.

### EffectSound/AudMix PCM route — LAB PASS, PRODUCT SUPERSEDED

**[PHYSICAL✓] [SUPERSEDED]** The RM/AudMix/EffectSound route can carry PCM to the DSP and remains useful as a laboratory probe. TEST6.1 also proved that simply giving it correct 44.1 kHz does not make it a native source: quality degraded and Sony SOUND EFFECT/SOUND MODE behavior did not match the golden path.

Do not use this route as the final AirPlay backend.

### Golden product reference

The acceptance reference remains:

```text
iPhone
  -> AirPlay on LG OLED C2
  -> ARC/optical
  -> native Frank input
  -> Sony SOUND EFFECT / speaker processing
  -> speakers
```

The final backend must converge before the Sony processing policy, not after it.

## 2. Current architecture — PARTY as native software AudioIn ingress

The current static reverse has moved beyond the older “PARTY is only a promising candidate” state.

### Static chain now proved

**[FIRMWARE✓] [KERNEL✓]**

```text
PB_MEDIA_AUDIO_PARTY = 29
  -> pb_start_media_playback()
  -> global SOUND EFFECT playback policy is configured
  -> pb_start_audio_in_playback()
  -> stream metadata = LPCM / stereo / 16-bit / PARTY sample rate
  -> normal playback manager ownership
  -> CLpAudioInMediaManager
  -> PARTY branch detected
  -> physical input switch is deliberately skipped
  -> native AudioIn/MPC path continues
```

Important consequences:

- PARTY is not the EffectSound/AudMix auxiliary injection route;
- PARTY enters normal AudioIn playback ownership;
- PARTY uses software LPCM and does not need the physical RCA/LINEIN connector;
- Sony's PARTY PCM is 4 bytes/frame: interleaved S16 stereo, matching Classic AirPlay decoded stereo PCM;
- native 44.1 kHz is supported;
- PARTY is therefore the strongest native ingress architecture currently known.

Detailed reverse anchors are maintained beside the probe in:

`diagnostics/xif-party-probe/REVERSE_NOTES.md`

## 3. Source policy

**[DESIGN]** AirPlay belongs exclusively to the user-selected **AUDIO** function.

Static routing anchors:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

The backend must never auto-switch the Frank merely because an AirPlay client connects. It may maintain session state in the background, but audio output is allowed only while the operator has selected AUDIO.

The PARTY listener start path itself does not call a FunctionStatus setter. Runtime source isolation will still be tested before PCM is permitted.

## 4. XIF boundary

`/usr/local/lib/libX2.so` is the Sony cross-process client library used to talk to the already-running `bdpprog` ownership domain.

The static XIF registry contains the exact services needed by the current plan, including:

```text
Party
Playback
Info
Event
```

The preferred backend design is therefore a client of Sony's existing playback owner, not a second MPC owner created from scratch.

### Correct library path

The exact rootfs path is:

```text
/usr/local/lib/libX2.so
```

The earlier `/usr/lib/libX2.so` assumption was caught before runtime and is superseded.

### Generated Sony `GetIF<>` pattern — PASS static

**[FIRMWARE✓]** A fresh audit of `libX2.so` confirmed the generic generated-stub acquisition sequence used by `GetIF<>`:

```text
getClientInfo(service)
  -> operator new
  -> generated 1-arg stub constructor(endpoint)
  -> postConstructor(errorHandler, communicationType)
  -> GetInterface()
```

The manual Party acquisition in the lifecycle bench now mirrors that exact sequence.

Cleanup was also corrected to match Sony ownership:

- successful interface acquisition -> normal `xXIF::ReleaseIF()`;
- pre-registration `GetInterface()` failure -> generated Party deleting destructor directly, not `ReleaseIF()`.

See `diagnostics/xif-party-probe/REVERSE_NOTES.md` for the exact addresses/vtable proof.

## 5. Probe gates

### Static architecture gate — PASS

**[FIRMWARE✓] [KERNEL✓]** PARTY has been statically proved as a software producer inside native AudioIn playback while avoiding physical-input selection.

### Gate A — read-only XIF status — BUILD/AUDIT PASS, RUNTIME PENDING

**Purpose:** prove the standalone XIF client boundary and real FunctionStatus values without any PARTY lifecycle or PCM activity.

Dedicated source:

```text
diagnostics/xif-party-probe/frank_xif_gateA_status.c
```

The executable contains only the XIF `Info` path needed to read `info_function_of_syscon_get()`; it contains no Party/Playback/start/stop/frequency/sample API.

Current accepted operator build:

```text
GitHub Actions run: 34677160780
artifact id:        10292054197
artifact ZIP SHA256:
1f1db7418799c31a5020320876048c8a15397cd187d137f31e8bed95a62d2f9e

frank_xif_gateA_status SHA256:
071911a7385a3e894357bcf21df5d48e9dcd278a87c9adedbbf933825eff2c7c
```

**[BUILD✓] Independent post-download audit passed:**

- ELF32 ARM / EABI5;
- CPU `arm1136jf-s`, ARMv6;
- soft-float;
- interpreter `/lib/ld-linux.so.3`;
- `NEEDED`: only `libc.so.6` and `libdl.so.2`;
- required symbol versions: `GLIBC_2.4` only;
- exact default path `/usr/local/lib/libX2.so` present;
- stale `/usr/lib/libX2.so` absent;
- Party / Playback / start / stop / frequency / PCM submission strings absent;
- bundled `.sha256` matches the executable exactly;
- bundled README is an operator-complete status-only runbook, including dynamic `/mnt/*` USB discovery and TV -> AUDIO procedure.

Drive handoff — these bytes match the build above:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive file ID: 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

The executable SHA stayed identical across the status-only package rebuilds. Earlier Gate A ZIPs are superseded as operator packages; use only the Drive handoff identified above/current run.

**[OPEN] Runtime Gate A has NOT been executed.**

Physical discriminant when the operator is available:

1. Frank manually on **TV** -> run status-only probe -> expected `FRANK_FUNCTION=4 (TV)`;
2. manually switch Frank to **AUDIO**;
3. run the same probe -> expected `FRANK_FUNCTION=9 (AUDIO)`;
4. any crash, ABI error or mismatch -> stop at Gate A and return to static analysis.

No PARTY start/stop/frequency programming or PCM belongs in Gate A.

### Gate B — lifecycle/source isolation, zero PCM — BUILD/AUDIT PASS, RUNTIME BLOCKED BY GATE A

The lifecycle source is self-contained:

```text
diagnostics/xif-party-probe/frank_xif_party_probe.c
```

Normal future command:

```text
--active cycle
```

Intended sequence:

```text
AUDIO(9) guard
  -> configure PARTY 44.1 kHz
  -> start listener
  -> settle
  -> verify source still AUDIO(9)
  -> PARTY STOP(0)
  -> settle
  -> verify source still AUDIO(9)
  -> exit
```

The old `guarded-start` success path that left PARTY running until a separate stop is **SUPERSEDED** and no longer exists.

Final CI after narrowing workflow triggers to executable inputs:

```text
GitHub Actions run: 34677050588
artifact id:        10292877505
artifact ZIP SHA256:
ec40b526c92d28c93e84e35a8813a4d88976be8b72801f8948fe93003c690641

frank_xif_party_probe SHA256:
1571c22dc2709aa1884e84fe99a31bef85a584829c49120c38f74a94406b109d
```

The Gate B ELF from this final run is byte-for-byte identical to the independently audited prior lifecycle build. **[BUILD✓]** Audit confirms:

- ELF32 ARM / EABI5 / ARMv6 / `arm1136jf-s`;
- interpreter `/lib/ld-linux.so.3`;
- only `libc.so.6` + `libdl.so.2` required;
- `GLIBC_2.4` only;
- self-contained source-before/start/source-while/stop/source-after markers present;
- rollback stop path present;
- stale `/usr/lib/libX2.so` absent;
- `req_party_output_samples_directly` and shared-array PCM submission APIs absent.

Gate B is **not authorized for physical execution yet** and is deliberately not staged in Drive `FROM_CHATGPT`. Gate A must pass first and its runtime result must be committed here.

### Gate C — PCM / SOUND EFFECT product gate

**NOT EXECUTED.** Only after Gate A and Gate B pass should a narrow PARTY PCM feed be built. The first physical PCM test must verify not just sound, but correct Sony SOUND EFFECT behavior and speaker distribution against the golden path.

## 6. What must not be reopened

Unless new evidence specifically contradicts them:

- AirPlay Classic protocol/mDNS/TLS/PIN investigation;
- Apple-Challenge entropy issue;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- TEST7 EffectSound variants;
- manual second ownership of MPC before proving the XIF/Party route fails;
- physical RCA/LINEIN selection as a requirement for PARTY.

## 7. Legacy firmware boundary

M16.R.0260 is installed and provides the current working access environment, but its historical 0258/0259/0260 modifications were created under the former DeepSeek/Cherry workflow and are **not canonized as trusted engineering**.

After AirPlay is declared complete, perform a clean audit/rebuild of that firmware work under current methodology. See `docs/legacy/README.md`.

## 8. Exact next action

All useful static/build/documentation work that does not require the real device is closed at this point.

Resume with the **physical read-only Gate A only**:

```text
1. Obtain the current handoff ZIP from Drive 00_TRANSFER/FROM_CHATGPT:
   frank_xif_gateA_status_2026-09-12.zip
2. Follow the bundled README; it discovers the USB mount dynamically.
3. With Frank manually on TV, execute Gate A and capture complete output.
   Expected FunctionStatus = 4.
4. Manually switch Frank to AUDIO and execute the same Gate A again.
   Expected FunctionStatus = 9.
5. Commit both outputs/results before authorizing Gate B runtime.
```

Do **not** execute the Gate B lifecycle probe before this file records Gate A runtime PASS.

No need to retrieve chats 03/04/05 before continuing; their validated conclusions have been promoted into this repository. Raw history remains indexed through `docs/ARCHIVE_INDEX.md` if a specific nuance is needed.
