# Frank — canonical current state

**Canonical scope:** AirPlay work validated under the current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed device state:** custom M16.R.0260 (**LEGACY-UNAUDITED** as a firmware implementation).  
**Static reverse baseline:** exact M16.R.0257 binaries/modules plus real-device runtime checks.  
**Current priority:** AirPlay Classic through the native Sony audio path.

> This is the restart point. In a new session, read this file and the latest `docs/worklog/` entry before retrieving archived chats.

## 1. Closed results

### AirPlay Classic transport — PASS

**[RUNTIME✓] [PHYSICAL✓]** Shairport Sync 5.5.1 Classic is stable on Frank. Connect/play, pause/resume, seek/track navigation and reconnect passed. The decisive old-platform fix was mbedTLS entropy via `/dev/urandom`.

Frozen accepted TEST5 artifact:

```text
SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
```

Frozen TEST5 configuration:

```text
SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Do not reopen Classic protocol/mDNS/TLS/PIN/Apple-Challenge hypotheses without contradictory evidence.

### Native 44.1 kHz — PASS

**[FIRMWARE✓] [RUNTIME✓]** Sony `SE_DEFAULT_FS` selector `0x00200152` accepts value `4` for 44.1 kHz and runtime clock probing measured approximately 44.1 kframes/s. “Frank is fixed at 48 kHz” is superseded.

### EffectSound/AudMix — LAB PASS, PRODUCT SUPERSEDED

**[PHYSICAL✓] [SUPERSEDED]** EffectSound can carry PCM and remains useful for laboratory work, but TEST6.1 did not behave like a native source under Sony SOUND EFFECT/speaker processing. Do not use it as final AirPlay ingress.

Golden product reference remains:

```text
iPhone -> LG OLED C2 AirPlay -> ARC/optical -> native Frank input -> Sony processing -> speakers
```

## 2. Current product architecture — PARTY inside native AudioIn/MPC

Static reverse now proves:

```text
PB_MEDIA_AUDIO_PARTY = 29
  -> pb_start_media_playback()
  -> global SOUND EFFECT policy configured
  -> pb_start_audio_in_playback()
  -> LPCM / stereo / 16-bit / PARTY sample rate
  -> normal playback manager ownership
  -> CLpAudioInMediaManager
  -> PARTY branch
  -> physical input switch deliberately skipped
  -> native AudioIn/MPC continues
```

Consequences:

- PARTY is not the late EffectSound/AudMix route;
- PARTY is a Sony software AudioIn producer;
- PARTY PCM is interleaved S16 stereo, 4 bytes/frame;
- 44.1 kHz is a native PARTY rate;
- PARTY does not require physical RCA/LINEIN selection;
- `bdpprog` remains playback/MPC owner.

Detailed anchors: `diagnostics/xif-party-probe/REVERSE_NOTES.md`.

## 3. Source policy

**[DESIGN]** AirPlay belongs exclusively to user-selected **AUDIO**.

Static routing:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

No automatic source switching. When the user is outside AUDIO, future backend code must not make AirPlay audible and must not accumulate stale PCM for a later burst.

## 4. XIF client boundary

Correct Sony client library path:

```text
/usr/local/lib/libX2.so
```

The earlier `/usr/lib/libX2.so` assumption is superseded.

The preferred standalone backend is an XIF client of the already-running Sony owner. Static registry contains `Info`, `Playback`, `Party`, `Event`.

Generated Sony `GetIF<>` acquisition pattern is statically closed:

```text
getClientInfo(service)
 -> operator new
 -> generated 1-arg stub constructor(endpoint)
 -> postConstructor(errorHandler, communicationType)
 -> GetInterface()
```

Cleanup rule:

- successfully acquired interface -> `xXIF::ReleaseIF()`;
- `GetInterface()` failure before registration -> generated deleting destructor directly.

## 5. Runtime gates

### Static architecture gate — PASS

**[FIRMWARE✓] [KERNEL✓]** PARTY is statically validated as the strongest native software ingress candidate.

### Gate A — read-only XIF FunctionStatus

Purpose: prove the standalone XIF `Info` boundary and runtime FunctionStatus values with no PARTY lifecycle and no PCM.

#### Physical precheck — PASS

Real Frank root shell showed:

```text
-rwxrwxr-x    1 root root 4744648 Jan  1  1970 /usr/local/lib/libX2.so
GATE_A_CANDIDATES=1
GATE_A_PATH=/mnt/sda1/frank_xif_gateA_status
```

#### Gate A v1 runtime — STOPPED CLEANLY AT LOADER BOUNDARY

First TV execution of the original eager-binding probe:

```text
LIBX2=/usr/local/lib/libX2.so
DLOPEN_FAIL /usr/local/lib/libX2.so: /usr/local/lib/libX2.so: undefined symbol: sqlite3_bind_int
RC=10
```

No XIF initialization or source query occurred. No PARTY/PCM call occurred.

Static explanation:

- `libX2.so` has SQLite and other host-provided imports as `R_ARM_JUMP_SLOT`/PLT references;
- those imports are not all declared in `libX2.so`'s own `DT_NEEDED` set;
- normal `bdpprog` declares `libX2.so` and `libsqlite3.so.0` as sibling dependencies, so Sony's host process provides the wider namespace;
- Gate A's exact `initialize -> GetIF<Info> -> info_function_of_syscon_get -> ReleaseIF -> finalize` path does not use SQLite/graphics/media host subsystems;
- all non-standard functions on the Gate A path resolve inside `libX2.so`; remaining runtime calls are standard C/C++ dependencies.

Therefore eager `RTLD_NOW` was the wrong standalone loader policy for this narrow client.

#### Gate A v2 — BUILD/AUDIT PASS, PHYSICAL TV READ NEXT

Correction:

```text
RTLD_LAZY | RTLD_GLOBAL
```

The v2 executable prints:

```text
LIBX2_BINDING=LAZY
```

Current accepted v2 build:

```text
GitHub Actions run: 34700674723
artifact id:        10299399133
artifact ZIP SHA256:
2608ebd5ecf9a9d8c3685c3a48023899b0ba56649992d2a5fe6ae7245d5675db

frank_xif_gateA_status SHA256:
c5a538f80cbb7dcc19b9541f956833ee13a1780607c25306262a6ba63f7d1fd7
```

Independent post-download audit: **PASS**

- ELF32 ARM / EABI5;
- `arm1136jf-s`, ARMv6, soft-float;
- interpreter `/lib/ld-linux.so.3`;
- `NEEDED`: `libc.so.6`, `libdl.so.2` only;
- `GLIBC_2.4` only;
- exact `/usr/local/lib/libX2.so` path;
- `LIBX2_BINDING=LAZY` present;
- stale `/usr/lib/libX2.so` absent;
- no Party/Playback/start/stop/frequency/buffer/PCM capability;
- bundled hash matches;
- bundled README documents the v1 loader result and v2 procedure.

Drive handoff was replaced **in place** and keeps the same ID:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive file ID: 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

**Current physical discriminant:** replace the old USB copy with v2, keep Frank manually on TV and run again. Expected:

```text
LIBX2_BINDING=LAZY
FRANK_FUNCTION=4 (TV)
GATE_A_STATUS_PASS
RC=0
```

Only after TV succeeds, manually switch to AUDIO and repeat; expected `FRANK_FUNCTION=9 (AUDIO)` and `RC=0`.

Any loader/symbol/XIF error or unexpected function value stops Gate A.

### Gate B — lifecycle/source isolation, zero PCM

Lifecycle logic remains designed as:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP(0)
 -> verify AUDIO(9)
 -> exit
```

However, the earlier Gate B artifact used the same eager `RTLD_NOW` loader assumption now disproved by Gate A v1. **That Gate B artifact is therefore superseded for physical use even though its lifecycle logic/build audit was otherwise valid.**

Do not stage or run Gate B yet. After Gate A passes, apply/audit the same standalone loader correction to Gate B before physical execution.

### Gate C — minimal native PCM / SOUND EFFECT

Not built or executed. Only after Gate A and corrected Gate B pass.

## 6. Closed routes / non-goals for current gate

Do not reopen without new evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- Apple-Challenge entropy issue;
- EffectSound as final product architecture;
- “Frank only supports 48 kHz”;
- TEST7 EffectSound variants;
- manual second MPC ownership before XIF/PARTY is disproved;
- physical RCA selection as a PARTY requirement.

## 7. Legacy firmware boundary

M16.R.0260 is installed and useful as the current access environment, but historical 0258/0259/0260 changes from the former DeepSeek/Cherry workflow are **LEGACY-UNAUDITED**. Audit/rebuild them only after AirPlay acceptance.

## 8. Exact next action

```text
1. Download the CURRENT Drive handoff:
   00_TRANSFER/FROM_CHATGPT/frank_xif_gateA_status_2026-09-12.zip
2. Replace the older Gate A files on the USB root with the v2 files.
3. Keep Frank manually on TV.
4. Locate the single probe again (or reuse P only after confirming the USB replacement).
5. Run v2 and capture complete output + RC.
6. Expected TV result:
   LIBX2_BINDING=LAZY
   FRANK_FUNCTION=4 (TV)
   GATE_A_STATUS_PASS
   RC=0
7. Only if TV passes, manually select AUDIO and run the same v2 binary again.
8. Commit both runtime results before any Gate B work.
```

Latest physical log: `docs/worklog/2026-09-12-gateA-runtime.md`.
