# 2026-09-14 — Gate A v5 physical symbol lookup discriminant

## Physical run 1 — narrow SYMTAB parser failure

Frank remained manually selected on **TV**. The first accepted Gate A v5 artifact was located at `/mnt/sda1/frank_func_status_mem` and verified by the operator wrapper with:

```text
GATE_A_V5_PROBE_COUNT=1
GATE_A_V5_PATH=/mnt/sda1/frank_func_status_mem
GATE_A_V5_HASH_METHOD=md5sum
GATE_A_V5_MD5=b8ecbe20c2a343493ca91ccaf62f9263
```

The probe then reported:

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

Classification: the first v5 implementation only scanned `SHT_SYMTAB`. This invalidated the narrower parser assumption, not the FunctionStatus architecture.

## v5 resolver correction

Source correction commit:

```text
0cb2ccdd5ed063ca70816cb16bd6a3d57691e03a
```

Workflow audit was tightened in:

```text
f527d56d7590e9273b5fe91c635c72323707979b
```

README/operator documentation was aligned in:

```text
663b74f5ca514aef3c35202565ebddb0e62aa002
```

The resolver now scans `SHT_SYMTAB` and `SHT_DYNSYM`, ignores undefined entries, rejects conflicting definitions, requires symbol size `1`, and still contains no historical FunctionStatus VA.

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

Drive handoff:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank-func-status-v5-armv6-dynsym.zip
Drive ID 15j98wokghqcEdJnzY6r_AhaDAaAuSnkp
```

## Physical run 2 — DYNSYM physical PASS, proc-mem read blocked

Frank remained manually on **TV**.

The operator wrapper first proved the exact canonical 0259 host identity and corrected probe identity:

```text
GATE_A_V5_BDPPROG_COUNT=1
GATE_A_V5_BDPPROG_PID=756
GATE_A_V5_BDPPROG_MD5=362dd6cac3be66fbc9d06616576a7846
GATE_A_V5_PROBE_COUNT=1
GATE_A_V5_PATH=/mnt/sda1/frank_func_status_mem
GATE_A_V5_PROBE_MD5=a23f8b65237c4e480fcfdfa10dd41e76
GATE_A_V5_SOURCE=TV
```

The corrected probe then physically confirmed the exact symbol source:

```text
BDPPROG_COUNT=1
BDPPROG_PID=756
BDPPROG_SIZE=25946932
ELF_IDENTITY=ELF32_ARM_ET_EXEC
ELF_SYMTAB_SECTIONS=0
ELF_DYNSYM_SECTIONS=1
FUNC_STATUS_SYMTAB_MATCHES=0
FUNC_STATUS_DYNSYM_MATCHES=1
FUNC_STATUS_SYMBOL_MATCHES=1
FUNC_STATUS_SYMBOL_CONFLICT=0
FUNC_STATUS_SYMBOL=_u1_Func_Status
FUNC_STATUS_ADDR=0x018e3823
FUNC_STATUS_SYMBOL_SIZE=1
FUNC_STATUS_MAP=018ce000-0299b000 rwxp
```

This is a physical confirmation that the accepted M16.R.0259 `bdpprog` exports exactly one defined `_u1_Func_Status` through `SHT_DYNSYM`, at the statically reversed address and with the expected size 1. The probe did not hardcode that address; it resolved it from the running executable.

The only failure occurred at the final process-memory read:

```text
GATE_A_V5_FAIL=READ_PROC_MEM n=-1 errno=3
RC=15
```

`errno=3` is `ESRCH`. Because the process identity, executable, symbol table and `/proc/756/maps` were all read successfully immediately before this failure, this result is classified as a `/proc/<pid>/mem` read-path/kernel-behavior issue, not a symbol-resolution failure or source-state result.

No FunctionStatus byte was read, so TV=4 is **not yet physically accepted**.

## Read-only proc-mem fallback discriminant

Linux documents `/proc/<pid>/mem` access through `open`, `read` and `lseek`. The next probe keeps the same exact host/symbol discovery but, if `pread()` fails, attempts only:

```text
lseek(mem_fd, resolved_symbol_address, SEEK_SET)
read(mem_fd, &value, 1)
```

No process writes, ptrace attach, signals, hardcoded target VA, XIF, PARTY or PCM are added.

Source fallback commit:

```text
3fca7cda34310a31db7bca2d3cb7071147cf0cb1
```

Workflow audit update:

```text
3f667bf2ddf06e52702cd26ebe9da594353f9f2c
```

README alignment:

```text
cde50725a3adc1b43967e7e9be31696adb55e577
```

### Fallback accepted build

GitHub Actions:

```text
run       34792708663
job       103819821756
artifact  10328830693
name      frank-func-status-v5-armv6
status    SUCCESS
```

Artifact ZIP:

```text
size    263,420
SHA256  5b95833e088c57541aca4085f958eed0339fb9d6732570ec0e6e73c61126e7ae
```

Probe ELF:

```text
name    frank_func_status_mem
size    866,340
SHA256  0e1d0494d6d33dda5873eb9d0a10a0b28a0724e88b7e4c390771422451742b68
MD5     240719a282e0e7eae86c258bf6700fd3
```

Independent audit:

```text
ELF32 LSB ARM / EABI5             PASS
soft-float ABI                    PASS
/lib/ld-linux.so.3                PASS
DT_NEEDED libc.so.6 only          PASS
GLIBC symbol versions 2.4 / 2.7   PASS
PROC_MEM_PREAD_FAIL marker        PASS
PROC_MEM_READ_METHOD=lseek_read   PASS
XIF/PARTY/Playback/PCM absent     PASS
hardcoded FunctionStatus VA absent PASS
```

Drive handoff:

```text
Frank AI Bridge/00_TRANSFER/FROM_CHATGPT/
frank-func-status-v5-armv6-procmem-fallback.zip
Drive ID 1lZsyavRE6e3WjfqE7mxc8uN09W1UCjEs
```

Authenticated Drive readback:

```text
size    263,420
SHA256  5b95833e088c57541aca4085f958eed0339fb9d6732570ec0e6e73c61126e7ae
DRIVE_BYTES_IDENTICAL=YES
```

Safety boundary remains:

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

Do not switch to AUDIO until the fallback read-only probe returns a clean TV observation. Gate B and Gate C remain blocked.
