# XIF PARTY / AudioIn reverse notes — M16.R.0257

Status: static + physical evidence for the native AirPlay ingress candidate. Addresses below belong to the exact M16.R.0257 baseline and must not be reused on another firmware without revalidation.

## Product invariant

AirPlay is assigned to user-selected **AUDIO**. It must never be audible while TV/ARC/optical or another Frank function is selected. The target is Sony's software PARTY producer inside native AudioIn/MPC playback, not EffectSound/AudMix.

## Function routing in `bdpprog`

`pb_func_trans_refresh_proc` @ `0x0057D620`:

- FunctionStatus `4` -> AudioIn table `2` (**TV**)
- FunctionStatus `9` -> AudioIn table `1` (**AUDIO**)

AUDIO remains the user-visible source slot; AirPlay must not auto-switch the front-panel/source state.

## PARTY playback construction

`pbk_party_listener_start` @ `0x00583058`:

- zeroes the 168-byte start structure;
- media type `29` at stack `+0x08`;
- input-table value `1` at stack `+0x74`;
- submits through `pb_send_appmsg()` @ `0x005913E0`.

It does not directly set FunctionStatus.

## PARTY reaches common AudioIn playback

`pb_start_media_playback` @ `0x005A56F4`:

1. calls `a_cfg_sound_effect_logic_playback()` @ `0x00549154` before source dispatch;
2. media `25`, `28`, `30` enter common AudioIn block `0x005A5C64`;
3. media `29` (PARTY) enters `0x005A5C14` for small preparation then falls through to the same common block;
4. common block calls `pb_start_audio_in_playback()` @ `0x00599AC8`.

Therefore PARTY is not a late EffectSound/post-output shortcut.

## PARTY stream description

Inside `pb_start_audio_in_playback` @ `0x00599AC8`, media `29` branch @ `0x00599C64` sets:

- channel mode `6` -> stereo;
- codec mode `4` -> LPCM;
- sample rate -> current PARTY frequency;
- sample size -> 16 bits;
- valid/enabled -> 1.

Then normal AudioIn table/playback-manager ownership continues.

## PARTY deliberately avoids physical input selection

`CLpAudioInMediaManager::fgIsMediaAudioParty()` @ `liblp.so:0x003DA07C` is `media == 29`.

`CLpAudioInMediaManager::mrSwitchAudioInput()` @ `0x003DA090` has distinct physical/USB/PARTY branches. The PARTY branch around `0x003DA3A4` returns success without calling `CLpAudioInMpcWrapper::mrSwitchAudioInput()`.

That is the key static isolation proof: PARTY remains inside AudioIn/MPC but does not select LINEIN, TV, HDMI or another physical producer.

The physical-input wrapper `CLpAudioInMpcWrapper::mrSwitchAudioInput(...)` @ `0x003FDADC` maps Sony input selectors and sends MPC command `39`; PARTY skips it.

## PARTY PCM / frequency

Software PARTY samples are interleaved S16 stereo:

```text
4 bytes/frame = 16-bit L + 16-bit R
```

Native PARTY frequency enum:

- `0` = 32000 Hz
- `1` = 44100 Hz
- `2` = 48000 Hz

Classic AirPlay therefore maps naturally to enum `1` / 44.1 kHz.

## XIF library / service registry

Exact Frank path:

```text
/usr/local/lib/libX2.so
```

`/usr/lib/libX2.so` is superseded/wrong for this rootfs.

Relevant interfaces:

- `xXIF::initialize()` / `finalize()`
- `GetIF<Info>()`, `GetIF<Playback>()`
- `getClientInfo()` / `ReleaseIF()`
- `Info::info_function_of_syscon_get()`
- `Playback::pbk_party_listener_start()`
- Party frequency/backpressure/direct/shared output/stop methods

Static registry @ `libX2.so:0x00381C7C`, 35 x 104-byte records:

```text
Party     index 11  identity 0.0  comm 1  endpoint STAR
Playback  index 19  identity 0.0  comm 1  endpoint STAR
Event     index 20  identity 0.0  comm 1  endpoint STAR
Info      index 21  identity 0.0  comm 1  endpoint STAR
```

## Generated `GetIF<>` construction / ownership

`GetIF<xXIF_CStubInfo>()` @ `0x0029DB54`, static-list path:

```text
find 104-byte service record
 -> endpoint @ +0x20 / communication type @ +0x1c
 -> operator new
 -> generated one-argument ctor(endpoint)
 -> postConstructor(errorHandler, communicationType)
 -> GetInterface()
```

Cleanup distinction:

- successfully acquired interface -> `xXIF::ReleaseIF()`;
- `GetInterface()` failure before registration -> generated deleting destructor directly.

`ReleaseIF()` @ `0x0032C898` performs bookkeeping then dispatches deleting destructor through vtable `+0x14`. Party vtable relocation resolves that slot to `_ZN15xXIF_CStubPartyD0Ev` @ `0x00377694`.

## Physical Gate A changed the standalone-XIF assumption

The service registry/API are real, but physical testing proved that **an independent process loading `libX2.so` does not automatically inherit the host runtime that Sony's `bdpprog` provides**.

### v1 — eager loader

Real TV:

```text
DLOPEN_FAIL ... undefined symbol: sqlite3_bind_int
RC=10
```

`libX2.so` has host/sibling PLT imports not all represented in its own `DT_NEEDED`. `RTLD_NOW` was superseded.

### v2 — lazy loader

`RTLD_LAZY | RTLD_GLOBAL` crossed `dlopen()`, then:

```text
STAGE=XIF_INITIALIZE
Segmentation fault
RC=139
```

### v3 — exact address proof

Real TV:

```text
LIBX2_BASE=0x40163000
XIF_INIT_PTR=0x4048f92c
STAGE=XIF_INITIALIZE
Segmentation fault
RC=139
```

```text
0x4048f92c - 0x40163000 = 0x0032c92c
```

This exactly equals static `xXIF::initialize()` and validates the physical mapping against the M16.R.0257 baseline.

## `xXIF::initialize()` exact early path

`xXIF::initialize()` @ `0x0032C92C` calls in order:

```text
xString::Initialize()                  0x0032F518
xXIF_ShAllocator::Initialize()         0x0032E66C
npCoreMutex_Create()                   0x001D24C8   (multiple)
xXIF_CStubCBHandler::GetInstance()     0x0033356C
xXIF_CStubCBHandler::Initialize()      0x003335F8
operator new(4)
```

### First host ABI imports

`xString::Initialize()` reaches:

```text
sPL_InitializeMutex(...)
```

PLT in libX2 resolves to undefined `_Z19sPL_InitializeMutexP11sPL_Mutex_tP12sMutexAttr_t`.

`bdpprog` export @ `0x0079CAA8` is exactly:

```text
pthread_mutex_init(mutex, NULL)
return 0
```

Related exact trivial host wrappers:

```text
sPL_Malloc(unsigned)  @ bdpprog:0x0079C3C0 -> malloc
sPL_Free(void*)       @ bdpprog:0x0079C3CC -> free
```

`xXIF_ShAllocator::Initialize()` later reaches:

```text
sRM_GetGlobalUniqueMsgGrpName(char*, int)
```

undefined in libX2; `bdpprog` export @ `0x007A1694`.

This function is **not trivial**: it enters Sony critical sections, uses process identity and `sRM_SharedMem` global state/global IDs, and formats the unique message-group name.

`xXIF_CStubCBHandler::Initialize()` later reaches:

```text
sMsg::CreateMsgQueue(1024)
```

undefined in libX2; `bdpprog` export @ `0x007C4C28`. It enters Sony `sMsg` queue-pool infrastructure.

`npCoreMutex_Create()` @ `0x001D24C8` was separately checked: its DI/EI path is internal to libX2 and does not introduce another host provider before the `sRM` boundary.

## Rootfs provider search — closed for current boundary

Dynamic-symbol audits of plausible rootfs libraries did **not** find providers for the required host ABI:

```text
libposlib.so.1.0.0
libipcdso.so
libppl.so
libmss.so
libmtk_rpcipc.so
liblp.so
```

So “load one forgotten Sony .so” is not the explanation for the initialization crash.

## Frank pthread ABI proof

Rootfs packfile:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
```

Exact extracted binary is ARM/EABI5 and exports:

```text
pthread_mutex_init@@GLIBC_2.4
__pthread_mutex_init@@GLIBC_2.4
```

Gate A v4 therefore does not directly link pthread through the modern build environment. It loads `/lib/libpthread.so.0` at runtime and resolves `pthread_mutex_init` with `dlsym()`.

## Gate A v4 — minimal host-ABI boundary diagnostic

Source: `frank_xif_gateA_status.c`.

The main ELF exports exact host mangled names:

```text
_Z19sPL_InitializeMutexP11sPL_Mutex_tP12sMutexAttr_t
_Z10sPL_Mallocj
_Z8sPL_FreePv
_Z29sRM_GetGlobalUniqueMsgGrpNamePci
_ZN4sMsg14CreateMsgQueueEj
```

Only the three statically proven trivial wrappers are implemented normally. Complex services are deliberate stops:

```text
sRM_GetGlobalUniqueMsgGrpName -> marker + _exit(90)
sMsg::CreateMsgQueue          -> marker + _exit(91)
```

No fake `sRM` shared state or fake `sMsg` queue semantics are attempted.

Final accepted v4 build:

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Independent post-download audit PASS:

- ARMv6/EABI5/soft-float; interpreter `/lib/ld-linux.so.3`;
- only `libc.so.6` + `libdl.so.2` in `DT_NEEDED`;
- `GLIBC_2.4` only;
- no undefined `pthread_mutex_init` and no link-time `libpthread` dependency;
- runtime `/lib/libpthread.so.0` path present;
- five host symbols exported in `.dynsym`;
- exact `/usr/local/lib/libX2.so` path;
- sRM/sMsg boundary markers present;
- no Party/Playback/lifecycle/PCM strings.

Expected physical boundary while Frank remains on TV:

```text
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=...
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

`RC=90` is a deliberate diagnostic boundary, **not Gate A PASS**.

If confirmed physically, the standalone-process design must be reassessed before advancing: prefer investigating a correct host-context bridge/integration rather than fabricating Sony `sRM`/`sMsg` runtime semantics.

## Gate B lifecycle bench — runtime blocked / old artifact superseded physically

Intended future lifecycle remains:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz
 -> start listener
 -> verify AUDIO(9)
 -> PARTY STOP(0)
 -> verify AUDIO(9)
 -> exit
```

The previous Gate B source corrected the old `guarded-start` behavior and has no PCM submission call, but its physical artifact inherited assumptions from before the Gate A host-runtime discovery. **Do not stage or run that artifact.** Gate B must be redesigned/rebuilt only after Gate A identifies the correct host-context strategy.

## Current conclusion

- Native PARTY/AudioIn architecture: **PASS static**.
- XIF registry / generated stub construction / cleanup: **PASS static**.
- Independent-process `libX2` host equivalence: **DISPROVED**; additional `bdpprog` host runtime is required.
- Gate A v4: **BUILD/AUDIT PASS; next physical TV-only discriminant**.
- Gate A final TV=4/AUDIO=9 acceptance: **OPEN**.
- Gate B runtime: **BLOCKED**.
- PCM/SOUND EFFECT native-quality gate: **NOT EXECUTED**.
