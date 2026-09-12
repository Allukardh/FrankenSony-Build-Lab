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

Static explanation:

- `libX2.so` does not declare `libsqlite3.so.0` in its own `DT_NEEDED` set;
- it nevertheless contains SQLite and other host-supplied PLT imports;
- normal `bdpprog` declares `libX2.so` and `libsqlite3.so.0` as sibling dependencies, supplying a wider process namespace;
- eager `RTLD_NOW` therefore resolves unrelated host symbols too early for the narrow standalone client.

v1 was superseded.

## Gate A v2 — lazy loader crossed, then SIGSEGV

Loader correction:

```text
RTLD_LAZY | RTLD_GLOBAL
```

Real Frank, still manually on TV:

```text
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
Segmentation fault
RC=139
```

Interpretation:

- `dlopen()` succeeded;
- execution progressed into the XIF initialization path;
- no FunctionStatus value was returned;
- no PARTY/Playback/PCM capability exists in the probe;
- AUDIO was not tested.

This is not the same failure as v1. It demonstrates that standalone XIF initialization itself expects additional Sony process state or initialization context.

## Static XIF initialization audit after v2

`xXIF::initialize()` is at `libX2.so:0x0032C92C` and performs multiple setup steps, including:

```text
xString::Initialize                    0x0032F518
xXIF_ShAllocator::Initialize           0x0032E66C
npCoreMutex_Create                     0x001D24C8
xXIF_CStubCBHandler::GetInstance       0x0033356C
xXIF_CStubCBHandler::Initialize        0x003335F8
```

`xXIF_ShAllocator::Initialize()` builds communication sets, acquires Local/Global communicator objects and invokes virtual allocator methods. A missing prerequisite can therefore produce an invalid object/vptr dereference.

Rather than guessing which prerequisite is absent, the next probe captures the exact ARM fault location first.

## Gate A diagnostic v3 — READY

Current diagnostic binary adds only process-local instrumentation:

- stage markers;
- mapped `libX2` base;
- XIF function pointers;
- `SIGSEGV/SIGBUS/SIGILL/SIGABRT` handler;
- ARM PC/LR/SP;
- `CRASH_LIBX2_OFFSET` and LR offset.

It remains status-only and contains no Party/Playback/start/stop/frequency/buffer/PCM API.

Accepted final build:

```text
CI run        34701294198
artifact      10299743948
ZIP SHA256    70a016a2703f5da46c16d07e09bf9b8c414ffde55e2c68493acf4757a3e9a1d0
ELF SHA256    b34167d7c05944a6c64ca265af3b24955cb83ad44f323cd563a275fc76ff35f1
```

Independent post-download audit passed ARMv6/EABI5/soft-float, `/lib/ld-linux.so.3`, `GLIBC_2.4`, `libc+libdl`, diagnostic markers, and absence of all active PARTY/PCM strings.

Drive handoff was replaced in place:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank_xif_gateA_status_2026-09-12.zip
Drive ID 13s3NgM_AKh1RYZjwMyNaYUIFKKGV7lh2
```

## Exact next physical action

1. Replace all older Gate A files on the USB root with the current ZIP contents.
2. Keep Frank manually on **TV**.
3. Confirm exactly one probe under `/mnt/*`.
4. Run once and capture complete output plus RC.
5. If `GATE_A_STATUS_PASS` with `FRANK_FUNCTION=4 (TV)` occurs, TV passes and AUDIO may then be tested.
6. If a `GATE_A_CRASH_CAUGHT` block occurs, stop after that one run. Symbolicate the captured PC/LR offsets before any new change.

Gate B and PCM remain blocked.
