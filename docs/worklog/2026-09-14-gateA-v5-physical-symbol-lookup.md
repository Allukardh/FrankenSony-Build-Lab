# 2026-09-14 — Gate A v5 physical symbol lookup discriminant

## Physical run

Frank remained manually selected on **TV**. The accepted Gate A v5 artifact was located at `/mnt/sda1/frank_func_status_mem` and verified by the operator wrapper with:

```text
GATE_A_V5_PROBE_COUNT=1
GATE_A_V5_PATH=/mnt/sda1/frank_func_status_mem
GATE_A_V5_HASH_METHOD=md5sum
GATE_A_V5_MD5=b8ecbe20c2a343493ca91ccaf62f9263
```

The probe itself then reported:

```text
GATE_A_V5=FUNCTION_STATUS_DYNAMIC_SYMBOL_READ
PROCESS_WRITE_CAPABILITY=NONE
PTRACE_USAGE=NONE
HARDCODED_STATUS_ADDRESS=NONE
BDPPROG_COUNT=1
BDPPROG_PID=756
BDPPROG_SIZE=25946932
ELF_IDENTITY=ELF32_ARM_ET_EXEC
FUNC_STATUS_SYMBOL_MATCHES=0
GATE_A_V5_FAIL=SYMBOL_LOOKUP
RC=12
```

## Classification

This is **not** a `/proc/<pid>/mem` permission failure, process crash, PARTY/audio event or source-state result. The probe stopped before any process-memory read because its symbol resolver found zero matches.

The first v5 implementation only scanned `SHT_SYMTAB`. Static reverse evidence describes `_u1_Func_Status` as an exact ELF symbol but does not require it to live in `SHT_SYMTAB`; an executable may expose the definition through `SHT_DYNSYM` instead.

Therefore the physical result invalidates the narrower parser assumption, not the FunctionStatus architecture.

## v5 resolver correction

Commit:

```text
0cb2ccdd5ed063ca70816cb16bd6a3d57691e03a
```

The resolver now:

- scans both `SHT_SYMTAB` and `SHT_DYNSYM`;
- ignores undefined (`SHN_UNDEF`) entries;
- reports section and match counts separately;
- accepts duplicate table entries only when they resolve to the same value and size;
- rejects conflicting definitions;
- still requires symbol size `1`;
- still contains no historical FunctionStatus VA.

Workflow audit was tightened in:

```text
f527d56d7590e9273b5fe91c635c72323707979b
```

Safety boundary remains unchanged:

```text
process writes       NONE
ptrace               NONE
signals              NONE
hardcoded status VA  NONE
libX2/XIF            NONE
PARTY lifecycle      NONE
PCM/audio APIs       NONE
```

## Gate state

Gate A v5 remains **ACTIVE / PHYSICAL PENDING**.

Do not switch to AUDIO until a corrected read-only probe produces a clean TV observation. Gate B and Gate C remain blocked.
