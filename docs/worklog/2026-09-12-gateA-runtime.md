# Gate A runtime worklog — 2026-09-12

## Physical precheck — PASS

Real Frank, root telnet shell:

```text
-rwxrwxr-x    1 root     root       4744648 Jan  1  1970 /usr/local/lib/libX2.so
GATE_A_CANDIDATES=1
GATE_A_PATH=/mnt/sda1/frank_xif_gateA_status
```

This confirms the exact `libX2.so` path on the running device and an unambiguous USB probe location.

## Gate A v1 — eager-binding loader failure

With Frank manually on TV:

```text
LIBX2=/usr/local/lib/libX2.so
DLOPEN_FAIL /usr/local/lib/libX2.so: /usr/local/lib/libX2.so: undefined symbol: sqlite3_bind_int
RC=10
```

No XIF initialization, interface acquisition, source query, PARTY lifecycle or PCM operation occurred.

Static explanation: `libX2.so` contains host-supplied PLT imports that are not all in its own `DT_NEEDED` set. Normal `bdpprog` supplies a wider process namespace. Eager `RTLD_NOW` was therefore unsuitable for this narrow standalone client. v1 is superseded.

## Gate A v2 — lazy loader crossed, then SIGSEGV

Changing only to:

```text
RTLD_LAZY | RTLD_GLOBAL
```

crossed `dlopen()` but the real TV run terminated during XIF initialization:

```text
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
Segmentation fault
RC=139
```

No FunctionStatus value was returned and AUDIO was not tested.

## Gate A v3 — runtime address proof

The instrumented real-TV run produced:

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

The signal handler did not emit its diagnostic block on this old runtime, but the stage/address evidence is decisive:

```text
0x4048f92c - 0x40163000 = 0x0032c92c
```

That is exactly the static M16.R.0257 address of `xXIF::initialize()` in the baseline `libX2.so`. Therefore the physical library, ASLR base calculation and static reverse are aligned, and the failure is inside XIF initialization rather than in path discovery or symbol lookup.

v3 accepted identity:

```text
CI run        34701294198
artifact      10299743948
ZIP SHA256    70a016a2703f5da46c16d07e09bf9b8c414ffde55e2c68493acf4757a3e9a1d0
ELF SHA256    b34167d7c05944a6c64ca265af3b24955cb83ad44f323cd563a275fc76ff35f1
```

## Static closure: `libX2.so` expects runtime symbols from `bdpprog`

`xXIF::initialize()` @ `0x0032C92C` performs XIF string/shared-allocator/mutex/callback initialization.

The first host-provided imports on that path were traced exactly:

```text
xString::Initialize()
 -> sPL_InitializeMutex(...)

xXIF_ShAllocator::Initialize()
 -> ... internal libX2 work ...
 -> sRM_GetGlobalUniqueMsgGrpName(...)

xXIF_CStubCBHandler::Initialize()
 -> ... internal libX2 work ...
 -> sMsg::CreateMsgQueue(1024)
```

These symbols are undefined in `libX2.so` and exported by `bdpprog`:

```text
sPL_InitializeMutex              bdpprog 0x0079CAA8
sRM_GetGlobalUniqueMsgGrpName    bdpprog 0x007A1694
sMsg::CreateMsgQueue             bdpprog 0x007C4C28
```

Plausible rootfs shared libraries were checked and do not dynamically export this host ABI, including:

```text
libposlib.so.1.0.0
libipcdso.so
libppl.so
libmss.so
libmtk_rpcipc.so
liblp.so
```

This rules out the simple “load one missing Sony .so” explanation.

### Trivial wrappers proven safe to reproduce

Exact `bdpprog` disassembly shows:

```text
sPL_InitializeMutex(mutex, attr):
    pthread_mutex_init(mutex, NULL)
    return 0

sPL_Malloc(size):
    return malloc(size)

sPL_Free(ptr):
    free(ptr)
```

These are host wrappers, not Sony shared-state protocols.

### Complex services deliberately NOT emulated

`sRM_GetGlobalUniqueMsgGrpName()` enters Sony critical sections, accesses `sRM_SharedMem` global state, uses process identity/global unique IDs and formats the shared message-group name.

`sMsg::CreateMsgQueue()` enters the Sony `sMsg` queue-pool infrastructure.

Neither is safe to fake from partial semantics merely to force Gate A forward.

## Exact Frank pthread runtime — verified

M16.R.0257 rootfs contains:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
```

The exact extracted ARM/EABI5 library exports:

```text
pthread_mutex_init@@GLIBC_2.4
__pthread_mutex_init@@GLIBC_2.4
```

Because modern glibc toolchains fold pthread into libc, v4 deliberately avoids direct link-time pthread binding. It loads `/lib/libpthread.so.0` on Frank with `dlopen()` and resolves `pthread_mutex_init` using `dlsym()`.

## Gate A v4 — minimal host-ABI boundary diagnostic

The main executable exports the exact mangled host names expected by the early XIF path:

```text
_Z19sPL_InitializeMutexP11sPL_Mutex_tP12sMutexAttr_t
_Z10sPL_Mallocj
_Z8sPL_FreePv
_Z29sRM_GetGlobalUniqueMsgGrpNamePci
_ZN4sMsg14CreateMsgQueueEj
```

Only the three statically proven trivial wrappers execute normally.

The first complex Sony runtime services are deliberate diagnostic stops:

```text
sRM_GetGlobalUniqueMsgGrpName -> marker + _exit(90)
sMsg::CreateMsgQueue          -> marker + _exit(91)
```

No fake `sRM_SharedMem`, process identity, critical-section protocol or `sMsg` queue infrastructure is created.

### Final v4 identity

```text
CI run        34702719216
artifact      10300334959
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
ELF SHA256    6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Independent post-download audit:

```text
ARMv6 / EABI5 / soft-float                PASS
/lib/ld-linux.so.3                        PASS
DT_NEEDED libc.so.6 + libdl.so.2 only     PASS
GLIBC_2.4 only                            PASS
undefined pthread_mutex_init              ABSENT
link-time libpthread dependency           ABSENT
runtime /lib/libpthread.so.0              PRESENT
/usr/local/lib/libX2.so                   PRESENT
five host ABI exports in .dynsym          PASS
sRM/sMsg deliberate boundary markers      PASS
Party/Playback/lifecycle/PCM strings       ABSENT
bundled ELF SHA256                        MATCH
```

### Drive handoff — COMPLETE AND BYTE-VERIFIED

Existing handoff was replaced in place, preserving its stable ID:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive ID      13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
size          268036 bytes
ZIP SHA256    23ab409ffa0c26218ac35246549245980da3f95254782f8d2720b5fe308fe90e
```

After replacement, the Drive file was downloaded again through the authenticated connector. Its SHA256 equals the GitHub v4 artifact ZIP and a direct byte comparison reported:

```text
DRIVE_BYTES_IDENTICAL=YES
```

## Gate A v4 physical host-boundary diagnostic — PASS

Frank remained manually on **TV**. The exact audited v4 ELF was verified on-device before execution:

```text
GATE_A_SHA256=6ed06b313e18e8c84fc854b398f7547ec4a039aeacf8bac363d3c3b41f0618dc
```

Observed output:

```text
GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=0x4016ac6c
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
GATE_A_HOST_SHIM_BOUNDARY=1
STAGE=DLOPEN_LIBX2
DLOPEN_OK handle=0x433e8
STAGE=DLSYM_XIF_API
LIBX2_BASE=0x40183000
XIF_INIT_PTR=0x404af92c
GETIF_INFO_PTR=0x40420b54
STAGE=XIF_INITIALIZE
HOST_SHIM=sPL_InitializeMutex

GATE_A_HOST_RUNTIME_BOUNDARY
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
GATE_A_HOST_RUNTIME_BOUNDARY_END
RC=90
```

Classification:

- **[PHYSICAL✓] diagnostic PASS** for the v4 discriminant;
- Frank's real pthread was loaded and resolved correctly;
- the statically proven trivial `sPL_InitializeMutex` shim executed;
- no crash occurred;
- the first complex host boundary was exactly `sRM_GetGlobalUniqueMsgGrpName`, as predicted;
- `RC=90` was the deliberate boundary exit, not an error return from Sony;
- no FunctionStatus value was read;
- AUDIO was not selected;
- no PARTY lifecycle or PCM call was present or executed.

This physically closes the assumption that a simple independent `libX2.so` process can reproduce the Sony host context. Do not extend the shim by inventing `sRM` or `sMsg` semantics.

## Architecture pivot after v4

Offline reverse immediately after the physical PASS found two cleaner Sony-native surfaces.

### Native FunctionStatus getter inside `bdpprog`

`info_function_of_syscon_get()` @ `0x0057DF64` is a direct host function, not an XIF client call. It reads registry ID `95` through `_playback_get_function_flash_value_syscon()` / `d_rw_registry()` and uses the host's current function byte at `0x018E3823` as fallback. `info_function_of_syscon_set()` @ `0x0057DE90` updates the same byte before propagating the function to syscon.

This creates a candidate read-only source guard that does not require standalone XIF. It still needs semantic/runtime validation for TV=4 and AUDIO=9 before product use.

### Native playback CLI contains PARTY lifecycle commands

`playback_cli_attach_cmd_tbl()` @ `0x0058EC84` attaches a real Sony CLI tree rooted at `playback`.

The reconstructed command table contains a `party` subtree whose handlers point directly to native host functions:

```text
playback party party_listener_start   -> _playback_cli_party_listener @ 0x0058D348
playback party party_singer_start     -> _playback_cli_party_singer   @ 0x0058D338
playback party party_stop             -> _playback_cli_party_stop     @ 0x0058D328
playback party get_party_state        -> _playback_cli_get_party_state @ 0x0058D2D0
playback party party_set_sample_rate  -> _party_set_sample_rate       @ 0x0058D2A0
```

The listener handler calls `pbk_party_listener_start()`; stop calls `pb_party_send_stop_internal_msg()`; sample-rate command calls `config_party_audio_frequency_set()`.

The CLI runtime opens `/dev/drvcli`, and its USB-side path is explicitly `/dev/ttyUSB0`. This is potentially the correct host-context bridge because commands execute inside the already initialized Sony `bdpprog` process rather than recreating XIF state externally.

No physical CLI/Party command has been authorized or executed from this discovery yet. First close the CLI access/handshake and source-read semantics offline/read-only.

## Current rule / next work

- v4 must not be rerun; its discriminant is closed.
- Frank may remain on TV; no AUDIO test yet.
- do not stage the old Gate B artifact.
- do not emulate Sony `sRM`/`sMsg`.
- continue static reverse of Sony CLI access (`/dev/drvcli`, `/dev/ttyUSB0`, access-right/handshake) and FunctionStatus state semantics.
- only after a narrow read-only path is fully specified should a new physical Gate A observation be proposed.
- Party lifecycle and PCM remain blocked until Gate A source guarding is closed and the host-context control path is understood.
