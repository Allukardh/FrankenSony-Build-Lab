# Frank XIF Gate A — status-only / host-runtime boundary diagnostic

This package contains the **physically read-only** Gate A probe for the Sony BDV-E2100 “Frank”. It still contains no PARTY/Playback lifecycle and no PCM submission capability.

## Purpose

Gate A ultimately exists to read Sony's official `FunctionStatus` through the `Info` XIF client. Physical runs have now shown that `libX2.so` was not designed as a self-contained standalone library: part of its client runtime is supplied by symbols exported by Sony's `bdpprog` host executable.

The current build therefore does **not** guess or emulate Sony's complex runtime. It reproduces only host wrappers whose `bdpprog` implementation was statically proven trivial, and deliberately stops at the first complex host service with a deterministic marker and return code.

Executable:

```text
frank_xif_gateA_status
```

Sony client library:

```text
/usr/local/lib/libX2.so
```

## Physical history

### v1 — eager binding stopped at loader boundary

TV run:

```text
LIBX2=/usr/local/lib/libX2.so
DLOPEN_FAIL /usr/local/lib/libX2.so: /usr/local/lib/libX2.so: undefined symbol: sqlite3_bind_int
RC=10
```

No XIF initialization occurred.

### v2 — lazy binding entered libX2

Changing only to `RTLD_LAZY | RTLD_GLOBAL` crossed `dlopen()` but `xXIF::initialize()` terminated with `SIGSEGV` / `RC=139`.

### v3 — exact runtime address proof

The instrumented TV run produced:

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

`0x4048f92c - 0x40163000 = 0x32c92c`, exactly matching the static M16.R.0257 symbol `xXIF::initialize()` in `libX2.so`. The crash handler itself did not receive/print a usable signal block, but the stage and address proof are sufficient to place the failure inside XIF initialization.

## Static cause now closed

`xXIF::initialize()` calls, in order, XIF string/shared-allocator/mutex/callback initialization. Reverse engineering then identified host imports that are **undefined in `libX2.so` but exported by `bdpprog`**.

The first relevant host boundaries are:

```text
sPL_InitializeMutex(...)
sRM_GetGlobalUniqueMsgGrpName(...)
sMsg::CreateMsgQueue(...)
```

Rootfs/shared-library checks did not find these exports in plausible Sony libraries including `libposlib`, `libipcdso`, `libppl`, `libmss`, `libmtk_rpcipc` and `liblp`. They are part of the host executable/runtime context.

The exact `bdpprog` implementation of `sPL_InitializeMutex` is trivial:

```text
pthread_mutex_init(mutex, NULL)
return 0
```

Likewise, `sPL_Malloc` and `sPL_Free` are direct `malloc`/`free` wrappers. Those three are reproduced exactly in the current diagnostic executable and exported under the exact Sony C++ mangled names.

By contrast, `sRM_GetGlobalUniqueMsgGrpName` uses Sony critical sections, process identity and `sRM_SharedMem` global state, while `sMsg::CreateMsgQueue` enters Sony message-queue infrastructure. **They are not emulated.**

## Frank pthread runtime — explicit glibc 2.12 binding

The exact M16.R.0257 rootfs contains:

```text
/lib/libpthread-2.12.2.so
/lib/libpthread.so.0 -> libpthread-2.12.2.so
```

and that library exports `pthread_mutex_init@@GLIBC_2.4`.

A modern cross-linker must not decide that `pthread_mutex_init` belongs to modern merged libc semantics. Therefore this probe deliberately has **no link-time `libpthread` dependency and no undefined `pthread_mutex_init` symbol**. Before loading `libX2.so`, it explicitly performs:

```text
dlopen("/lib/libpthread.so.0", RTLD_NOW | RTLD_GLOBAL)
dlsym(..., "pthread_mutex_init")
```

The trivial Sony `sPL_InitializeMutex` shim then calls that resolved function pointer. This makes the diagnostic use Frank's own glibc 2.12 pthread implementation rather than the build host's model.

Expected markers before XIF loading:

```text
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=...
```

## Current build — minimal host ABI + deliberate boundary traps

The main probe exports:

```text
_Z19sPL_InitializeMutexP11sPL_Mutex_tP12sMutexAttr_t
_Z10sPL_Mallocj
_Z8sPL_FreePv
_Z29sRM_GetGlobalUniqueMsgGrpNamePci
_ZN4sMsg14CreateMsgQueueEj
```

The first three implement only the statically proven trivial Sony wrappers. The latter two are diagnostic traps.

Expected first complex boundary:

```text
GATE_A_HOST_RUNTIME_BOUNDARY
HOST_RUNTIME_BOUNDARY=sRM_GetGlobalUniqueMsgGrpName
HOST_RUNTIME_EMULATION=NOT_ATTEMPTED
HOST_RUNTIME_RC=90
GATE_A_HOST_RUNTIME_BOUNDARY_END
RC=90
```

If an alternate initialization path reaches Sony's message queue first, the equivalent `sMsg::CreateMsgQueue` trap exits with `RC=91`.

Neither result is Gate A PASS. It is a controlled architecture discriminant that replaces an opaque crash with the exact missing host-runtime boundary.

## Safety / scope

The current probe does not:

- change the selected Frank source;
- start PARTY;
- configure PARTY frequency;
- submit PCM;
- stop playback;
- write NAND/MTD/UBI or persistent configuration;
- emulate Sony `sRM` shared-memory semantics;
- emulate Sony `sMsg` queue semantics.

The only new process-local behavior is creation of ordinary pthread mutex state used by the standalone probe itself, matching the exact trivial `bdpprog` wrapper and using Frank's own `/lib/libpthread.so.0` implementation.

## Runtime procedure — TV only

Extract the current ZIP to the **root of the USB drive**, replacing every older Gate A copy. Keep together:

```text
README.md
frank_xif_gateA_status
frank_xif_gateA_status.sha256
```

Keep Frank manually on **TV**. Do **not** switch to AUDIO for this boundary diagnostic.

Locate one probe dynamically:

```sh
N=0
P=
for p in /mnt/*/frank_xif_gateA_status; do
    [ -f "$p" ] || continue
    N=$((N+1))
    P="$p"
done
echo "GATE_A_CANDIDATES=$N"
echo "GATE_A_PATH=$P"
```

Only when `GATE_A_CANDIDATES=1`:

```sh
chmod 755 "$P"
"$P"
echo "RC=$?"
```

Preserve the complete output and execute this build only once for the discriminant.

The most useful expected path is:

```text
GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR
STAGE=DLOPEN_LIBPTHREAD
FRANK_PTHREAD=/lib/libpthread.so.0
PTHREAD_MUTEX_INIT_PTR=...
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
GATE_A_HOST_SHIM_BOUNDARY=1
STAGE=DLOPEN_LIBX2
DLOPEN_OK ...
STAGE=DLSYM_XIF_API
LIBX2_BASE=...
XIF_INIT_PTR=...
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

If a different error/crash occurs, stop and preserve the complete output. Do not retry repeatedly and do not proceed to AUDIO.

## Gate A PASS definition remains unchanged

The project-level Gate A passes only when a safe client strategy eventually produces both:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

with normal completion. The present host-boundary diagnostic is intentionally earlier than that PASS condition.

Gate B remains blocked, and PCM remains unauthorized, until Gate A is genuinely closed.

## Integrity

Verify `frank_xif_gateA_status` against the bundled `.sha256`. The authoritative artifact identity and current decision point are maintained in `docs/CANONICAL_STATE.md` and the latest Gate A worklog.
