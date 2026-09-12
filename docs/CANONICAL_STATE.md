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

## 4. XIF boundary — standalone assumption under active validation

Correct Sony client library path:

```text
/usr/local/lib/libX2.so
```

The earlier `/usr/lib/libX2.so` path is superseded.

Static registry contains `Info`, `Playback`, `Party`, `Event`, and the generated `GetIF<>` acquisition/cleanup pattern is closed. However, physical Gate A has now proved that **loading `libX2.so` from an independent process is not equivalent to running inside Sony's `bdpprog` host context**.

Generated Sony acquisition pattern:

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

### `libX2.so` host-runtime dependency — STATIC CLOSED

`xXIF::initialize()` is exactly at `libX2.so:0x0032C92C`. It initializes XIF string/shared-allocator/mutex/callback infrastructure and reaches symbols that are **undefined in `libX2.so` but exported by the Sony `bdpprog` executable**.

First relevant host boundaries:

```text
sPL_InitializeMutex(...)
sRM_GetGlobalUniqueMsgGrpName(...)
sMsg::CreateMsgQueue(...)
```

Rootfs/shared-library inspection found no provider for those symbols in the plausible Sony libraries checked (`libposlib`, `libipcdso`, `libppl`, `libmss`, `libmtk_rpcipc`, `liblp`). They belong to the executable-host runtime rather than a forgotten shared library.

Exact trivial `bdpprog` wrappers proved safe to reproduce for diagnosis:

```text
sPL_InitializeMutex(mutex, attr):
    pthread_mutex_init(mutex, NULL)
    return 0

sPL_Malloc(size):
    return malloc(size)

sPL_Free(ptr):
    free(ptr)
```

By contrast:

- `sRM_GetGlobalUniqueMsgGrpName()` uses Sony critical sections, process identity and `sRM_SharedMem` global state;
- `sMsg::CreateMsgQueue()` enters Sony message-queue/pool infrastructure.

**Do not fake those complex semantics merely to force XIF forward.**

### Exact Frank pthread runtime

M16.R.0257 rootfs contains:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
```

The exact library exports `pthread_mutex_init@@GLIBC_2.4`. Current diagnostic v4 deliberately avoids a modern link-time pthread interpretation: the main ELF has no `libpthread` `DT_NEEDED` and no undefined `pthread_mutex_init`; it loads `/lib/libpthread.so.0` on Frank with `dlopen()` and resolves `pthread_mutex_init` via `dlsym()`.

## 5. Runtime gates

### Static architecture gate — PASS

**[FIRMWARE✓] [KERNEL✓]** PARTY remains the strongest native software ingress architecture.

### Gate A — read-only XIF FunctionStatus — ACTIVE

Gate A still has the final acceptance target:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

No PARTY lifecycle and no PCM are allowed during Gate A.

#### Physical precheck — PASS

```text
-rwxrwxr-x    1 root root 4744648 Jan  1  1970 /usr/local/lib/libX2.so
GATE_A_CANDIDATES=1
GATE_A_PATH=/mnt/sda1/frank_xif_gateA_status
```

#### Gate A v1 — eager loader disproved

Real TV run:

```text
LIBX2=/usr/local/lib/libX2.so
DLOPEN_FAIL /usr/local/lib/libX2.so: /usr/local/lib/libX2.so: undefined symbol: sqlite3_bind_int
RC=10
```

No XIF initialization/source query occurred. `RTLD_NOW` is superseded for this diagnostic path.

#### Gate A v2 — lazy loader crossed, then SIGSEGV

Real TV run after changing only to `RTLD_LAZY | RTLD_GLOBAL`:

```text
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
Segmentation fault
RC=139
```

This proved the loader boundary was crossed but XIF host prerequisites were still missing.

#### Gate A v3 — exact runtime address proof

Real TV run:

```text
GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
STAGE=DLOPEN_LIBX2
DLOPEN_OK handle=0x42028
STAGE=DLSYM_XIF_API
LIBX2_BASE=0x40163000
XIF_INIT_PTR=0x4048f92c
GETIF_INFO_PTR=0x40400b54
STAGE=XIF_INITIALIZE
Segmentation fault
RC=139
```

Runtime mapping proof:

```text
0x4048f92c - 0x40163000 = 0x0032c92c
```

That is exactly the static M16.R.0257 `xXIF::initialize()` address. Physical library mapping and our static reverse therefore match exactly.

#### Gate A v4 — MINIMAL HOST-ABI BOUNDARY DIAGNOSTIC — BUILD/AUDIT PASS, NEXT PHYSICAL TEST

Purpose: replace the opaque initialization crash with a deterministic proof of the first genuine `bdpprog` host-runtime boundary.

The executable exports the exact mangled host names required by the early XIF path:

```text
_Z19sPL_InitializeMutexP11sPL_Mutex_tP12sMutexAttr_t
_Z10sPL_Mallocj
_Z8sPL_FreePv
_Z29sRM_GetGlobalUniqueMsgGrpNamePci
_ZN4sMsg14CreateMsgQueueEj
```

Policy:

- `sPL_InitializeMutex`, `sPL_Malloc`, `sPL_Free`: reproduce only the statically proven trivial Sony wrappers;
- `sRM_GetGlobalUniqueMsgGrpName`: deliberate boundary trap, exits `90`;
- `sMsg::CreateMsgQueue`: deliberate boundary trap, exits `91`;
- no emulation of Sony shared-memory/message-queue semantics.

Final accepted v4 package:

```text
GitHub Actions run: 34702719216
artifact id:        10300334959
ZIP SHA256:         23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256:         6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

**[BUILD✓] Independent post-download audit PASS:**

- bundled SHA256 matches executable;
- ELF32 ARM / EABI5 / ARMv6 / `arm1136jf-s` / soft-float;
- interpreter `/lib/ld-linux.so.3`;
- `NEEDED`: only `libc.so.6`, `libdl.so.2`;
- symbol versions: `GLIBC_2.4` only;
- no undefined `pthread_mutex_init`;
- no link-time `libpthread.so.0` dependency;
- exact runtime `/lib/libpthread.so.0` path present;
- exact `/usr/local/lib/libX2.so` path present;
- all five host ABI symbols present in `.dynsym`;
- required XIF/host-boundary markers present;
- stale `/usr/lib/libX2.so` absent;
- Party/Playback/lifecycle/PCM strings absent;
- final packaged README documents Frank's glibc 2.12 pthread binding and TV-only boundary procedure.

Expected strongest physical discriminant while Frank stays manually on **TV**:

```text
GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=...
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
GATE_A_HOST_SHIM_BOUNDARY=1
...
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex
...
GATE_A_HOST_RUNTIME_BOUNDARY
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
GATE_A_HOST_RUNTIME_BOUNDARY_END
RC=90
```

`RC=90` here is **not Gate A PASS and not a crash**. It is a deliberate diagnostic success condition proving that the independent XIF client reaches a genuine `bdpprog` host-runtime boundary.

If v4 confirms this boundary, the next work is architectural/static: evaluate a correct host-context bridge/integration versus reproducing Sony runtime from sufficient evidence. Do **not** implement fake `sRM`/`sMsg` semantics.

**Do not switch to AUDIO during v4.** AUDIO remains blocked until a safe client strategy can complete the TV read cleanly.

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

The earlier Gate B artifact inherited the disproved standalone/eager-loader assumptions and is **superseded for physical use**. Do not stage/run it. Gate B must be redesigned/rebuilt only after Gate A determines the correct XIF host-context strategy.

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
- physical RCA selection as a PARTY requirement;
- “just preload another Sony .so” as explanation for the current XIF init crash: plausible providers were checked and do not export the required host ABI.

## 7. Legacy firmware boundary

M16.R.0260 is installed and useful as the access environment, but historical 0258/0259/0260 changes from the former DeepSeek/Cherry workflow are **LEGACY-UNAUDITED**. Audit/rebuild them only after AirPlay acceptance.

## 8. Exact next action

```text
1. Use the CURRENT Drive handoff:
   00_TRANSFER/FROM_CHATGPT/frank_xif_gateA_status_2026-09-12.zip
2. Replace every older Gate A file on the USB root.
3. Keep Frank manually on TV. Do NOT select AUDIO.
4. Confirm exactly one probe under /mnt/*.
5. Run v4 exactly once and preserve complete output + RC.
6. Expected discriminant: Frank pthread loads, trivial sPL mutex shim executes,
   then deliberate sRM boundary marker with RC=90.
7. If any different error/crash occurs, stop after that single execution.
8. Commit the physical result before deciding the next architecture step.
```

Latest physical log: `docs/worklog/2026-09-12-gateA-runtime.md`.
