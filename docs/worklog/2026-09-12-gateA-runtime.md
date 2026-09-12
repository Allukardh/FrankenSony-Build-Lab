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

`xXIF::initialize()` @ `0x0032C92C` performs, in order, XIF string/shared-allocator/mutex/callback initialization.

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

## Gate A v4 — minimal host-ABI boundary diagnostic

The next probe exports the exact mangled host names from the main executable (`--export-dynamic`). It reproduces only the three trivial wrappers above.

For the first complex runtime services it installs deliberate diagnostic traps:

```text
sRM_GetGlobalUniqueMsgGrpName -> marker + _exit(90)
sMsg::CreateMsgQueue          -> marker + _exit(91)
```

Expected strongest discriminant on TV:

```text
HOST_SHIM=sPL_InitializeMutex
...
GATE_A_HOST_RUNTIME_BOUNDARY
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
GATE_A_HOST_RUNTIME_BOUNDARY_END
RC=90
```

This is **not Gate A PASS**. It is intended to replace the opaque SIGSEGV with a deterministic proof that the standalone XIF route reaches a genuine `bdpprog` host-runtime boundary.

If v4 confirms that boundary, the next decision is architectural: either reproduce the required Sony runtime correctly from sufficient evidence, or abandon the standalone-XIF-process assumption in favor of a host-context integration. Do not fake `sRM`/`sMsg` semantics.

## Current physical rule

- Frank stays manually on **TV**.
- Do not rerun v1/v2/v3.
- Run v4 only after CI + independent artifact audit + Drive handoff replacement are complete.
- Do not switch to AUDIO.
- Gate B and PCM remain blocked.
