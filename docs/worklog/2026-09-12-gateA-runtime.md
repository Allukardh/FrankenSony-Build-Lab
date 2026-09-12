# Gate A runtime worklog — 2026-09-12

## Physical precheck — PASS

Real Frank, root telnet shell:

```text
-rwxrwxr-x    1 root     root       4744648 Jan  1  1970 /usr/local/lib/libX2.so
GATE_A_CANDIDATES=1
GATE_A_PATH=/mnt/sda1/frank_xif_gateA_status
```

This confirms the expected `libX2.so` path on the running device and an unambiguous USB probe location.

## Gate A v1 first TV execution — clean loader failure

With Frank manually on TV, the status-only probe produced:

```text
LIBX2=/usr/local/lib/libX2.so
DLOPEN_FAIL /usr/local/lib/libX2.so: /usr/local/lib/libX2.so: undefined symbol: sqlite3_bind_int
RC=10
```

No XIF initialization, interface acquisition, source query, PARTY lifecycle or PCM operation occurred. The failure is before the Gate A functional discriminant and is not a FunctionStatus mismatch.

## Static explanation

Exact `libX2.so` dynamic audit:

- `libX2.so` does **not** declare `libsqlite3.so.0` in its own `DT_NEEDED` set;
- `sqlite3_bind_int` and the other SQLite imports are undefined `R_ARM_JUMP_SLOT`/PLT references in `libX2.so`;
- the Sony `bdpprog` executable declares both `libX2.so` and `libsqlite3.so.0` as sibling `DT_NEEDED` dependencies, so normal Sony process startup supplies SQLite in the host namespace;
- `libX2.so` also carries other host-provided PLT references for unrelated graphics/media subsystems, so recreating the whole `bdpprog` dependency namespace merely to read `Info` would be unnecessary and brittle.

The exact Gate A call path was re-audited:

```text
xXIF::initialize
 -> GetIF<Info>
 -> Info::info_function_of_syscon_get
 -> xXIF::ReleaseIF
 -> xXIF::finalize
```

All non-standard calls on that narrow path resolve to functions defined inside `libX2.so`; ordinary allocation/string/runtime calls come from its declared standard C/C++ dependencies. None of the SQLite/graphics host-only PLT imports belongs to the Gate A path.

## Gate A v2 correction

The standalone loader was changed from:

```text
RTLD_NOW | RTLD_GLOBAL
```

to:

```text
RTLD_LAZY | RTLD_GLOBAL
```

This avoids eagerly resolving unrelated host-only PLT entries while retaining global visibility for generated XIF stubs. The executable remains physically status-only; no Party/Playback/start/stop/frequency/PCM capability was introduced.

Gate A v2 prints `LIBX2_BINDING=LAZY` so the operator can distinguish it from the superseded v1 executable.

## Current state

- Gate A v1 runtime: **STOPPED CLEANLY at loader boundary**; superseded.
- Gate A v2 source/workflow: committed; CI/audit in progress at this checkpoint.
- Do not run the old v1 executable again.
- Do not switch to AUDIO or run Gate B until Gate A v2 successfully reads TV=4 first.
