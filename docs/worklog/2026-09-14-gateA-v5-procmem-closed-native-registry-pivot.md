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

Therefore the Gate A source observation uses the native, in-process Sony read:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

This runs inside the already initialized `bdpprog` runtime and reads the same registry item used by Sony's own FunctionStatus getter. It does not recreate XIF, read another process's memory, invoke PARTY, inject PCM, or switch the selected source.

## Quiet-baseline output caveat

On the final M16.R.0259 quiet/reset-proof baseline, a bare:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

returned no visible value. This was not interpreted as zero or as a failed registry read.

The service-CLI handler prints through Sony's diagnostic path. Historical physical work had already established the paired runtime commands:

```text
log_stop
  -> d_diag_set_log_stop(1)
  -> cli_boot_set_polling_print(1)
  -> diagnostic/direct output visible

log_stop_fn
  -> d_diag_set_log_stop(0)
  -> cli_boot_set_polling_print(0)
  -> temporary direct diagnostic mode ended
```

The operator explicitly authorized temporary runtime log enabling for this read-only gate. No persistent registry or firmware write is involved.

## Physical run 4 — native TV observation PASS

Frank remained manually selected on **TV**.

Operator executed:

```text
Command>log_stop

<Booting> LOG not output

Command>setreg_rw r FUNCTION_OF_SYSCON

FUNCTION_OF_SYSCON: 0x04

Command>
```

Classification:

```text
native Sony registry read          PHYSICAL PASS
registry item                      FUNCTION_OF_SYSCON / ID 95
selected source                    TV
observed value                     0x04
expected TV FunctionStatus         4
match                              YES
PARTY lifecycle                    NONE
PCM/audio APIs                     NONE
persistent writes                  NONE
```

This closes the **TV half of Gate A** as PHYSICAL PASS.

The result also cross-validates the earlier independent static routing reverse:

```text
TV = FunctionStatus 4
```

using the Sony-native registry surface consumed by the FunctionStatus getter itself.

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

`setreg_rw w ...` remains explicitly out of scope.

## Remaining Gate A acceptance sequence

1. End the temporary diagnostic-direct mode with `log_stop_fn`.
2. Manually select **AUDIO** using the normal Frank UI/remote.
3. Re-enter/authenticate the Sony service CLI if source switching leaves the current CLI session.
4. Temporarily run `log_stop` again if required for visible registry output.
5. Run only `setreg_rw r FUNCTION_OF_SYSCON`.
6. Expected native value: `0x09`.
7. End temporary diagnostic-direct mode with `log_stop_fn`.

A clean AUDIO observation of `0x09` closes Gate A completely.

Current state:

```text
TV half    PHYSICAL PASS (0x04)
AUDIO half PHYSICAL PENDING
Gate A     ACTIVE
Gate B     BLOCKED
Gate C     BLOCKED
```
