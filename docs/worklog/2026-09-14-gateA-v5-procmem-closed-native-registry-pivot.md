# 2026-09-14 — Gate A v5 proc-mem closure and native registry pivot

## Physical run 3 — proc-mem fallback also blocked

Frank remained manually selected on **TV**.

The accepted fallback probe and canonical host identities were confirmed:

```text
GATE_A_V5_BDPPROG_COUNT=1
GATE_A_V5_BDPPROG_PID=756
GATE_A_V5_BDPPROG_MD5=362dd6cac3be66fbc9d06616576a7846
GATE_A_V5_PROBE_COUNT=1
GATE_A_V5_PATH=/mnt/sda1/frank_func_status_mem
GATE_A_V5_PROBE_MD5=240719a282e0e7eae86c258bf6700fd3
GATE_A_V5_SOURCE=TV
```

The ELF/symbol evidence remained identical and clean:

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

Both read mechanisms then failed with the same vendor-kernel behavior:

```text
PROC_MEM_PREAD_FAIL n=-1 errno=3
PROC_MEM_READ_FAIL n=-1 errno=3
GATE_A_V5_FAIL=READ_PROC_MEM
RC=15
```

`errno=3` is `ESRCH`.

## Closed conclusion for `/proc/<pid>/mem`

The process exists, its executable is readable, its exact canonical identity is confirmed, its maps are readable, and `_u1_Func_Status` is physically resolved from the running executable. Both `pread()` and `lseek()+read()` on `/proc/<pid>/mem` nevertheless fail with `ESRCH`.

Therefore the `/proc/<pid>/mem` approach is **CLOSED** for this Frank kernel/vendor build.

Do not escalate this gate to:

```text
ptrace
/dev/mem
/proc/kcore
process injection
process writes
```

The symbol-reverse result remains a physical PASS; only the external process-memory read surface is rejected.

## Native Sony registry pivot

Fresh static reverse of the exact Sony `bdpprog` used by this project identified the registry item consumed by the native FunctionStatus getter.

Relevant functions:

```text
info_function_of_syscon_get               @ 0x0057DF64
_playback_get_function_flash_value_syscon @ 0x00564B1C
d_rw_registry                             @ 0x00795C58
```

`_playback_get_function_flash_value_syscon()` reads registry numeric ID **95**, size one byte. `info_function_of_syscon_get()` uses that registry value when available and only falls back to `_u1_Func_Status` if the registry read fails.

The native service-CLI `setreg_rw` handler uses the same Sony registry descriptor table. Reversing that table identified numeric ID 95 as:

```text
FUNCTION_OF_SYSCON
```

Registry descriptor facts:

```text
descriptor table entries = 259
table index               = 184
numeric ID                = 95 (0x5f)
name                      = FUNCTION_OF_SYSCON
```

The service CLI read syntax is already physically established on the accepted M16.R.0259 baseline:

```text
setreg_rw r <ITEM>
```

Therefore the next Gate A source observation is the native, in-process Sony read:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

This runs inside the already initialized `bdpprog` runtime and reads the same registry item used by Sony's own FunctionStatus getter. It does not recreate XIF, read another process's memory, invoke PARTY, inject PCM, or switch the selected source.

## Safety boundary

For this Gate A pivot:

```text
registry operation      READ only
source switching        manual operator only
PARTY lifecycle         NONE
PCM/audio APIs          NONE
process-memory access   NONE
ptrace                   NONE
persistent writes       NONE
```

`setreg_rw w ...` is explicitly out of scope.

## Acceptance sequence

1. Frank remains manually on **TV**.
2. Run only `setreg_rw r FUNCTION_OF_SYSCON` in the accepted Sony service CLI.
3. Preserve the full CLI output.
4. A clean value corresponding to `4` closes the TV half.
5. Only then manually select **AUDIO** and repeat the same read; expected value is `9`.

Until both physical source observations are accepted, Gate A remains **ACTIVE / PHYSICAL PENDING**. Gate B and Gate C remain blocked.
