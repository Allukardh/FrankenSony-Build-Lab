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

The only filesystem metadata change in the runbook below is `chmod` on the USB copy of the probe if needed after extraction.

## Before going to the Frank

1. Extract this ZIP to the **root of a USB drive**.
2. Keep these three files together:

```text
README.md
frank_xif_gateA_status
frank_xif_gateA_status.sha256
```

3. If convenient on the computer, verify the executable against the bundled `.sha256` file before inserting the USB into the Frank.

## Runtime procedure — Gate A

Open the normal root telnet shell on the Frank. The commands below deliberately discover the USB mount dynamically; do not assume `sda1`, `sdb1`, etc.

### 1. Read-only library precheck

```sh
ls -l /usr/local/lib/libX2.so
```

If that exact file is missing, **do not execute the probe**. Preserve the output and stop at Gate A.

### 2. Locate exactly one probe on mounted media

Paste:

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

Expected:

```text
GATE_A_CANDIDATES=1
```

If the count is anything other than `1`, **do not run the binary**. Fix the USB/mount ambiguity first.

### 3. Frank manually on TV — first read

Select **TV** manually on the Frank before running this step.

```sh
if [ "$N" -eq 1 ]; then
    chmod 755 "$P"
    "$P"
else
    echo "GATE_A_ABORT: expected exactly one probe"
fi
```

The important expected lines are:

```text
FRANK_FUNCTION=4 (TV)
GATE_A_STATUS_PASS
```

There may also be normal Sony/XIF diagnostic output around those lines. Preserve/copy the **complete terminal output**.

If the process crashes, reports `DLOPEN_FAIL`, `SYMBOL_FAIL`, `XIF_INIT_FAIL`, `GETIF_INFO_FAIL`, `FUNCTION_GET_FAIL`, or returns a function other than `4`, stop. Do not proceed to Gate B.

### 4. Frank manually on AUDIO — second read

Without rebooting and without changing anything through software, manually select **AUDIO** on the Frank. Then execute the same already-located binary again:

```sh
"$P"
```

The important expected lines are:

```text
FRANK_FUNCTION=9 (AUDIO)
GATE_A_STATUS_PASS
```

Again preserve/copy the **complete terminal output**.

If the result is not `9`, or any XIF/ABI error/crash occurs, stop at Gate A.

## PASS definition

Gate A passes only if both observations occur on the real Frank:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

with two successful `GATE_A_STATUS_PASS` completions and no crash/source change caused by the probe.

Gate A PASS authorizes only a project-state update. It does **not** itself authorize PCM. The separate Gate B lifecycle test remains blocked until the canonical GitHub state records this runtime result.

## Integrity

Verify `frank_xif_gateA_status` against the bundled `frank_xif_gateA_status.sha256` before use.

The authoritative artifact identity and current project gate are maintained in `docs/CANONICAL_STATE.md`.
