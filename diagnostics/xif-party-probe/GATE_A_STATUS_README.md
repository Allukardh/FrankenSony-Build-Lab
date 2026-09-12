# Frank XIF Gate A — status-only

This package contains the **physically read-only** Gate A probe for the Sony BDV-E2100 “Frank”.

## Purpose

Validate only the standalone Sony XIF `Info` client boundary and read the current official `FunctionStatus` from the already-running Frank software.

The executable is:

```text
frank_xif_gateA_status
```

It loads Sony's client library from the exact rootfs path:

```text
/usr/local/lib/libX2.so
```

and uses only the `Info` interface needed for `info_function_of_syscon_get()`.

## Safety / scope

Gate A is deliberately incapable of exercising the active audio lifecycle. The executable contains no Playback/Party start, stop, frequency, buffer or sample-submission API.

It does not:

- change the selected Frank source;
- start PARTY;
- configure an audio frequency;
- send PCM;
- stop playback;
- write NAND/MTD/UBI or any persistent state.

## Expected test

Run the same binary twice, with the source changed manually on the Frank between runs:

1. Frank on **TV** → expected `FRANK_FUNCTION=4 (TV)`.
2. Frank on **AUDIO** → expected `FRANK_FUNCTION=9 (AUDIO)`.

A successful query ends with:

```text
GATE_A_STATUS_PASS
```

Any XIF/dlopen/ABI error, crash, or unexpected function value means **stop at Gate A** and return to static analysis. Do not proceed to the lifecycle probe.

## Integrity

Verify `frank_xif_gateA_status` against the bundled `frank_xif_gateA_status.sha256` before use.

The canonical project state and the exact accepted artifact hash are maintained in `docs/CANONICAL_STATE.md` after CI and independent audit.
