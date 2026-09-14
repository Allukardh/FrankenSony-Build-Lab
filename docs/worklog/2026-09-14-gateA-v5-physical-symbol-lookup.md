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

Source correction commit:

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

README/operator documentation was aligned in:

```text
663b74f5ca514aef3c35202565ebddb0e62aa002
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

## Corrected accepted build

GitHub Actions:

```text
run       34792367460
artifact  10328388984
name      frank-func-status-v5-armv6
build     SUCCESS
```

Artifact ZIP:

```text
size    262,641
SHA256  0f273a5202b3557120db25a368819b0f1535ae407aca6ab3482a7c61f1c8ebc6
```

Probe ELF:

```text
name    frank_func_status_mem
size    865,360
SHA256  33ed12f478026be0409710a376c44bc49b287f8dfe1b33a9ae8fea70272596c6
MD5     a23f8b65237c4e480fcfdfa10dd41e76
```

Independent post-download audit:

```text
ELF32 LSB ARM / EABI5              PASS
ARM soft-float ABI                 PASS
/lib/ld-linux.so.3                 PASS
DT_NEEDED libc.so.6 only           PASS
GLIBC symbol versions 2.4 / 2.7    PASS
SYMTAB/DYNSYM telemetry present    PASS
historical FunctionStatus VA absent PASS
XIF/PARTY/Playback/PCM strings absent PASS
```

## Drive handoff

Uploaded/replaced at:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank-func-status-v5-armv6-dynsym.zip
```

Drive ID:

```text
15j98wokghqcEdJnzY6r_AhaDAaAuSnkp
```

Authenticated Drive readback:

```text
size    262,641
SHA256  0f273a5202b3557120db25a368819b0f1535ae407aca6ab3482a7c61f1c8ebc6
DRIVE_BYTES_IDENTICAL=YES
```

## Next physical step

Frank must remain on **TV**.

Before executing the corrected probe, verify the running canonical 0259 `bdpprog` identity:

```text
expected MD5 362dd6cac3be66fbc9d06616576a7846
```

Then verify the corrected probe MD5:

```text
expected MD5 a23f8b65237c4e480fcfdfa10dd41e76
```

Only after both identities match may the read-only probe run. Do not switch to AUDIO until a clean TV observation is returned.

## Gate state

Gate A v5 remains **ACTIVE / PHYSICAL PENDING**.

Gate B and Gate C remain blocked.
