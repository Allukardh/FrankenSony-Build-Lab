# Frank Gate A v5 — dynamic `_u1_Func_Status` read

This probe replaces the failed standalone-XIF FunctionStatus strategy.

## Why v5 exists

Physical Gate A v4 proved that an independent process cannot initialize Sony `libX2.so` as if it were `bdpprog`: early XIF initialization reaches host-runtime services exported by the `bdpprog` executable itself. v4 deliberately stopped at `sRM_GetGlobalUniqueMsgGrpName` with `RC=90`, proving that boundary without emulating Sony shared-memory/message-queue semantics.

A lower-level source guard exists inside `bdpprog`: the global byte symbol:

```text
_u1_Func_Status
```

The current canonical physical baseline is **M16.R.0259 reset-proof**, whose accepted `bdpprog` identity is:

```text
size    25,946,932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

Gate A v5 deliberately does **not** hardcode an address from any historical build. It resolves `_u1_Func_Status` from the exact executable backing the running `bdpprog` process.

## Design

v5 is a standalone read-only ELF that:

1. finds exactly one process whose `/proc/<pid>/comm` is `bdpprog`;
2. opens `/proc/<pid>/exe` read-only;
3. validates ELF32 little-endian ARM `ET_EXEC`;
4. parses both `SHT_SYMTAB` and `SHT_DYNSYM` plus each linked string table from the running executable;
5. ignores undefined (`SHN_UNDEF`) entries and searches for exact defined symbols named `_u1_Func_Status`;
6. accepts duplicate table entries only when they resolve to the same value and size, and rejects conflicting definitions;
7. requires the resolved symbol size to be exactly one byte;
8. obtains the symbol `st_value` from the exact running executable;
9. confirms that address lies in a readable mapping in `/proc/<pid>/maps`;
10. opens `/proc/<pid>/mem` **O_RDONLY** and reads exactly one byte;
11. reports TV=4, AUDIO=9 or OTHER.

It does not use XIF, `ptrace`, process signals, process writes, Party lifecycle, audio APIs or PCM.

The resolver reports table evidence explicitly:

```text
ELF_SYMTAB_SECTIONS=...
ELF_DYNSYM_SECTIONS=...
FUNC_STATUS_SYMTAB_MATCHES=...
FUNC_STATUS_DYNSYM_MATCHES=...
FUNC_STATUS_SYMBOL_MATCHES=...
FUNC_STATUS_SYMBOL_CONFLICT=0
```

## Safety invariants

Expected audit markers:

```text
PROCESS_WRITE_CAPABILITY=NONE
PTRACE_USAGE=NONE
HARDCODED_STATUS_ADDRESS=NONE
```

The source must contain no actual ptrace request, no `/usr/local/lib/libX2.so`, no Party/Playback/PCM strings and no hardcoded legacy `_u1_Func_Status` address.

All target files are opened with `O_RDONLY`. `/proc/<pid>/mem` is read with one-byte `pread()` only.

## Physical history

The first physical v5 run on 2026-09-14 stopped safely with:

```text
ELF_IDENTITY=ELF32_ARM_ET_EXEC
FUNC_STATUS_SYMBOL_MATCHES=0
GATE_A_V5_FAIL=SYMBOL_LOOKUP
RC=12
```

That first implementation scanned only `SHT_SYMTAB`. No `/proc/<pid>/mem` read occurred. The resolver was then corrected to inspect both ELF symbol-table types while preserving the same read-only safety boundary.

## Acceptance

### TV observation

With Frank manually on TV:

```text
FUNC_STATUS_SYMBOL=_u1_Func_Status
FUNC_STATUS_SYMBOL_SIZE=1
FUNC_STATUS_DEC=4
FUNC_STATUS_NAME=TV
GATE_A_V5_READ_PASS
```

### AUDIO observation

Only after TV passes cleanly, manually select AUDIO and run the same probe again:

```text
FUNC_STATUS_SYMBOL=_u1_Func_Status
FUNC_STATUS_SYMBOL_SIZE=1
FUNC_STATUS_DEC=9
FUNC_STATUS_NAME=AUDIO
GATE_A_V5_READ_PASS
```

TV=4 followed by AUDIO=9 closes Gate A for source gating.

If `/proc/<pid>/mem` is denied by the old kernel, preserve the output and stop. Do not add `ptrace` as an automatic workaround.
