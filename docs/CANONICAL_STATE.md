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

```text
TEST5 artifact SHA256:
c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e

TEST5 config SHA256:
1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Do not reopen Classic protocol/mDNS/TLS/PIN/Apple-Challenge hypotheses without contradictory evidence.

### Native 44.1 kHz — PASS

**[FIRMWARE✓] [RUNTIME✓]** Sony `SE_DEFAULT_FS` selector `0x00200152` accepts value `4` for 44.1 kHz and runtime clock probing measured approximately 44.1 kframes/s. “Frank is fixed at 48 kHz” is superseded.

### EffectSound/AudMix — LAB PASS, PRODUCT SUPERSEDED

**[PHYSICAL✓] [SUPERSEDED]** EffectSound can carry PCM and remains useful for laboratory work, but TEST6.1 did not behave like a native source under Sony SOUND EFFECT/speaker processing. Do not use it as final AirPlay ingress.

Golden reference:

```text
iPhone -> LG OLED C2 AirPlay -> ARC/optical -> native Frank input -> Sony processing -> speakers
```

## 2. Current product architecture — PARTY inside native AudioIn/MPC

Static reverse proves:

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

- PARTY is a Sony software AudioIn producer, not the late EffectSound path;
- PARTY PCM is interleaved S16 stereo, 4 bytes/frame;
- 44.1 kHz is a native PARTY rate;
- PARTY does not require physical RCA/LINEIN selection;
- `bdpprog` remains playback/MPC owner.

Detailed anchors: `diagnostics/xif-party-probe/REVERSE_NOTES.md`.

## 3. Source policy

**[DESIGN]** AirPlay belongs exclusively to user-selected **AUDIO**.

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

No automatic source switching. Outside AUDIO, future backend code must not make AirPlay audible and must not accumulate stale PCM for a later burst.

## 4. XIF boundary

Correct Sony client path:

```text
/usr/local/lib/libX2.so
```

The earlier `/usr/lib/libX2.so` path is superseded.

Preferred backend: standalone XIF client of the already-running Sony playback owner. Static registry contains `Info`, `Playback`, `Party`, `Event`.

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
- pre-registration `GetInterface()` failure -> generated deleting destructor directly.

## 5. Runtime gates

### Static architecture gate — PASS

**[FIRMWARE✓] [KERNEL✓]** PARTY remains the strongest native software ingress architecture.

### Gate A — read-only XIF FunctionStatus — ACTIVE

Purpose: prove the standalone XIF `Info` boundary and real FunctionStatus values with no PARTY lifecycle and no PCM.

#### Physical precheck — PASS

Real Frank root shell:

```text
-rwxrwxr-x    1 root root 4744648 Jan  1  1970 /usr/local/lib/libX2.so
GATE_A_CANDIDATES=1
GATE_A_PATH=/mnt/sda1/frank_xif_gateA_status
```

#### Gate A v1 — eager loader disproved

TV execution:

```text
LIBX2=/usr/local/lib/libX2.so
DLOPEN_FAIL /usr/local/lib/libX2.so: /usr/local/lib/libX2.so: undefined symbol: sqlite3_bind_int
RC=10
```

Interpretation:

- no XIF initialization or source query occurred;
- no PARTY/PCM activity occurred;
- `libX2.so` contains host-supplied PLT imports not all represented in its own `DT_NEEDED`;
- normal `bdpprog` provides a wider process namespace including SQLite;
- eager `RTLD_NOW` is unsuitable for this narrow standalone client.

#### Gate A v2 — lazy loader crossed, then SIGSEGV

Correction was only:

```text
RTLD_LAZY | RTLD_GLOBAL
```

Real TV execution:

```text
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
Segmentation fault
RC=139
```

This is a different and useful discriminant:

- `dlopen()` succeeded;
- execution entered the XIF initialization path;
- no `FunctionStatus` result was produced;
- no PARTY/Playback/PCM symbol exists in the probe;
- AUDIO was not tested and remains blocked.

Static reverse of `xXIF::initialize()` (`libX2.so:0x0032C92C`) shows it is not a trivial initializer. It performs, among other steps:

```text
xString::Initialize                    0x0032F518
xXIF_ShAllocator::Initialize           0x0032E66C
npCoreMutex_Create                     0x001D24C8
xXIF_CStubCBHandler::GetInstance       0x0033356C
xXIF_CStubCBHandler::Initialize        0x003335F8
```

`xXIF_ShAllocator::Initialize()` creates communication-set state and reaches Local/Global communicator objects via virtual calls. A missing Sony process prerequisite can therefore cause a null/invalid object crash even though `dlopen()` itself succeeds.

Do not guess the prerequisite. The next build instruments the fault address first.

#### Gate A diagnostic v3 — BUILD/AUDIT PASS, NEXT PHYSICAL TEST

The current probe keeps the same status-only XIF path and adds only process-local crash diagnostics:

- stage markers before/after loader/API/init/query/release/finalize;
- `SIGSEGV`, `SIGBUS`, `SIGILL`, `SIGABRT` handlers;
- ARM PC/LR/SP reporting;
- `libX2` mapped base;
- computed `CRASH_LIBX2_OFFSET` / LR offset.

It still contains **no Party/Playback/start/stop/frequency/buffer/PCM capability**.

Final accepted diagnostic build:

```text
GitHub Actions run: 34701294198
artifact id:        10299743948
artifact ZIP SHA256:
70a016a2703f5da46c16d07e09bf9b8c414ffde55e2c68493acf4757a3e9a1d0

frank_xif_gateA_status SHA256:
b34167d7c05944a6c64ca265af3b24955cb83ad44f323cd563a275fc76ff35f1
```

**[BUILD✓] Independent post-download audit PASS:**

- ELF32 ARM / EABI5 / ARMv6 / `arm1136jf-s` / soft-float;
- interpreter `/lib/ld-linux.so.3`;
- `NEEDED`: only `libc.so.6`, `libdl.so.2`;
- symbol versions: `GLIBC_2.4` only;
- exact `/usr/local/lib/libX2.so` path;
- `LIBX2_BINDING=LAZY` present;
- crash diagnostic markers present;
- stale `/usr/lib/libX2.so` absent;
- Party/Playback/lifecycle/PCM strings absent;
- bundled hash matches.

Drive handoff has been replaced **in place** and retains the same ID:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive file ID: 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

Current physical discriminant: replace the USB copy with this diagnostic package, keep Frank manually on **TV**, execute exactly once and preserve complete output.

If initialization succeeds, continue toward expected:

```text
FRANK_FUNCTION=4 (TV)
GATE_A_STATUS_PASS
RC=0
```

If it faults, preserve the complete `GATE_A_CRASH_CAUGHT ... GATE_A_CRASH_END` block. The PC/LR offsets will be symbolicated against the exact M16.R.0257 `libX2.so` before any new hypothesis is tested.

**Do not switch to AUDIO until TV produces a clean Gate A PASS.**

### Gate B — lifecycle/source isolation, zero PCM — BLOCKED

Intended future lifecycle remains:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz
 -> start
 -> verify AUDIO(9)
 -> PARTY STOP(0)
 -> verify AUDIO(9)
 -> exit
```

The earlier Gate B artifact inherited the disproved eager `RTLD_NOW` assumption and is **superseded for physical use**. Do not stage/run it. After Gate A passes, Gate B must be rebuilt/re-audited for the proven standalone XIF initialization requirements.

### Gate C — PCM / SOUND EFFECT — BLOCKED

Not built or executed. Only after Gate A and corrected Gate B pass.

## 6. Closed routes / non-goals for current gate

Do not reopen without new evidence:

- AirPlay Classic protocol/mDNS/TLS/PIN;
- Apple-Challenge entropy issue;
- EffectSound as product architecture;
- “Frank only supports 48 kHz”;
- TEST7 EffectSound variants;
- manual second MPC ownership before XIF/PARTY is disproved;
- physical RCA selection as a PARTY requirement.

## 7. Legacy firmware boundary

M16.R.0260 is installed and useful as the access environment, but historical 0258/0259/0260 changes from the former DeepSeek/Cherry workflow are **LEGACY-UNAUDITED**. Audit/rebuild them only after AirPlay acceptance.

## 8. Exact next action

```text
1. Download the CURRENT Drive handoff:
   00_TRANSFER/FROM_CHATGPT/frank_xif_gateA_status_2026-09-12.zip
2. Replace all older Gate A files on the USB root.
3. Keep Frank manually on TV.
4. Confirm exactly one probe under /mnt/*.
5. Run the diagnostic Gate A once and capture complete output + RC.
6. If GATE_A_STATUS_PASS / TV=4 occurs, then and only then proceed to AUDIO.
7. If GATE_A_CRASH_CAUGHT occurs, stop after that execution and symbolicate PC/LR offsets before changing anything else.
```

Latest physical log: `docs/worklog/2026-09-12-gateA-runtime.md`.
