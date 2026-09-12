# Frank XIF Gate A — status-only

This package contains the **physically read-only** Gate A probe for the Sony BDV-E2100 “Frank”.

## Purpose

Validate only the standalone Sony XIF `Info` client boundary and read the current official `FunctionStatus` from the already-running Frank software.

The executable is:

```text
frank_xif_gateA_status
```

It loads Sony's client library from:

```text
/usr/local/lib/libX2.so
```

and contains no PARTY/Playback lifecycle or PCM submission capability.

## Runtime history that led to this diagnostic build

### v1 — eager loader stopped at dlopen

The first physical TV attempt used eager symbol binding and failed before XIF initialization:

```text
DLOPEN_FAIL ... undefined symbol: sqlite3_bind_int
RC=10
```

Static audit showed that `libX2.so` was built for Sony's broader `bdpprog` process namespace and contains PLT references to sibling host libraries that are not all listed in `libX2.so`'s own `DT_NEEDED` set.

### v2 — lazy loader entered libX2, then SIGSEGV

The second physical TV attempt switched only to:

```text
RTLD_LAZY | RTLD_GLOBAL
```

It passed `dlopen()` but then terminated with:

```text
LIBX2=/usr/local/lib/libX2.so
LIBX2_BINDING=LAZY
Segmentation fault
RC=139
```

This proves the loader boundary itself was crossed. The crash occurred during the first XIF initialization path before any FunctionStatus result, PARTY lifecycle or PCM operation.

Static reverse of `xXIF::initialize()` shows that it initializes Sony XIF shared-allocator/callback infrastructure and several mutexes before normal interface acquisition. The current build therefore adds **process-local crash instrumentation only** so the next physical run can identify the exact ARM fault PC/LR/offset rather than changing another hypothesis blindly.

## Current diagnostic output

The current Gate A still uses lazy loading and additionally prints stage markers such as:

```text
GATE_A_CRASH_DIAGNOSTICS=ARM_PC_LR
STAGE=DLOPEN_LIBX2
DLOPEN_OK ...
STAGE=DLSYM_XIF_API
LIBX2_BASE=...
XIF_INIT_PTR=...
STAGE=XIF_INITIALIZE
```

If the process faults, the installed signal handler prints a block like:

```text
GATE_A_CRASH_CAUGHT
CRASH_SIGNAL=...
CRASH_STAGE=...
CRASH_ADDR=...
CRASH_PC=...
CRASH_LR=...
CRASH_SP=...
LIBX2_BASE=...
CRASH_LIBX2_OFFSET=...
CRASH_LR_LIBX2_OFFSET=...
GATE_A_CRASH_END
```

These values are diagnostic only; they do not modify Sony source/audio state.

## Safety / scope

Gate A is deliberately incapable of exercising the active audio lifecycle. It does not:

- change the selected Frank source;
- start PARTY;
- configure PARTY frequency;
- send PCM;
- stop playback;
- write NAND/MTD/UBI or persistent configuration.

The crash handler only reports process-local register/fault information and exits the probe.

## Before the Frank

Extract this ZIP to the **root of the USB drive**, replacing all older Gate A files. Keep together:

```text
README.md
frank_xif_gateA_status
frank_xif_gateA_status.sha256
```

## Runtime procedure — TV only until a clean read succeeds

Keep the Frank manually on **TV**. Do not switch to AUDIO unless the TV run reaches `GATE_A_STATUS_PASS`.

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

Only if `GATE_A_CANDIDATES=1`:

```sh
chmod 755 "$P"
"$P"
echo "RC=$?"
```

Preserve the **complete output**.

A successful TV read still requires:

```text
FRANK_FUNCTION=4 (TV)
GATE_A_STATUS_PASS
RC=0
```

If instead a `GATE_A_CRASH_CAUGHT` block appears, stop after that one execution and return the complete block for static symbolication. Do not rerun repeatedly and do not proceed to AUDIO.

## PASS definition

Gate A passes only when both physical observations eventually complete normally:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

with `GATE_A_STATUS_PASS` and `RC=0` for each. AUDIO is attempted only after TV succeeds.

Gate A PASS does not authorize PCM by itself. Gate B remains separately gated.

## Integrity

Verify `frank_xif_gateA_status` against the bundled `frank_xif_gateA_status.sha256` before use. The authoritative artifact identity and current gate are maintained in `docs/CANONICAL_STATE.md`.
