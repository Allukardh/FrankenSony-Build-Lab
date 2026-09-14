# 2026-09-14 — Gate A v5 native FunctionStatus PHYSICAL PASS

## Executive result

AirPlay FunctionStatus Gate A v5 is **CLOSED / PHYSICAL PASS** on the real Sony BDV-E2100 Frank running the accepted M16.R.0259 reset-proof baseline.

The accepted source guard is the Sony-native registry item consumed by the FunctionStatus getter:

```text
registry numeric ID  95 (0x5f)
Sony item name        FUNCTION_OF_SYSCON
native getter path    info_function_of_syscon_get()
```

Physical observations:

```text
TV selected manually     -> FUNCTION_OF_SYSCON: 0x04 -> PASS
AUDIO selected manually  -> FUNCTION_OF_SYSCON: 0x09 -> PASS
```

This independently confirms the static routing reverse:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

No automatic source switching occurred.

## Accepted physical sequence

### TV

Frank was manually on TV. Because the final 0259 quiet baseline suppresses ordinary diagnostic output, the operator temporarily enabled the Sony runtime diagnostic/direct-print mode:

```text
Command>log_stop

<Booting> LOG not output

Command>setreg_rw r FUNCTION_OF_SYSCON

FUNCTION_OF_SYSCON: 0x04

Command>
```

Classification:

```text
selected source       TV
observed value        0x04
expected value        0x04
match                 YES
```

### AUDIO

The operator ended the temporary diagnostic mode, manually selected AUDIO through the normal Frank UI/remote, then repeated the same Sony-native read with temporary diagnostic visibility enabled.

Observed result:

```text
Command>setreg_rw r FUNCTION_OF_SYSCON

FUNCTION_OF_SYSCON: 0x09

Command>
```

Classification:

```text
selected source       AUDIO
observed value        0x09
expected value        0x09
match                 YES
```

## Why this is the accepted Gate A surface

Earlier Gate A v5 work physically proved that the canonical M16.R.0259 `bdpprog` exports exactly one defined `_u1_Func_Status` symbol through `.dynsym`, size one byte, at the independently reversed address. External `/proc/<pid>/mem` observation was then rejected because both `pread()` and `lseek()+read()` fail with `ESRCH` on this vendor kernel.

The project therefore pivoted to the native Sony registry path instead of escalating to ptrace, process injection, `/dev/mem` or other invasive mechanisms.

Static reverse established:

```text
_playback_get_function_flash_value_syscon()
 -> d_rw_registry(95, ...)

registry 95
 -> FUNCTION_OF_SYSCON

info_function_of_syscon_get()
 -> use registry 95 when available
 -> fallback to _u1_Func_Status only if registry read fails
```

The physical TV/AUDIO observations now validate this source semantic using the already initialized Sony host runtime itself.

## Safety record

Gate A performed no product-audio action:

```text
persistent registry writes   NONE
process writes               NONE
ptrace                       NONE
source auto-switching        NONE
XIF emulation                NONE
PARTY lifecycle              NONE
PCM injection                NONE
firmware/NAND writes         NONE
```

`log_stop` / `log_stop_fn` were used only as temporary runtime output controls so the existing Sony `setreg_rw r` response could be observed on the quiet 0259 baseline.

## Gate transition

Final status:

```text
M16.R.0259 baseline        PHYSICAL PASS
AirPlay Classic transport PHYSICAL PASS
native 44.1 kHz           PASS
Gate A FunctionStatus     PHYSICAL PASS / CLOSED
Gate B PARTY lifecycle    UNBLOCKED / ACTIVE NEXT
Gate C native PCM         BLOCKED
```

Gate B remains **zero PCM**. Its purpose is only to validate native PARTY lifecycle and source isolation while AUDIO is manually selected:

```text
AUDIO(9) guard
 -> configure PARTY 44.1 kHz
 -> start PARTY lifecycle
 -> verify lifecycle/state
 -> verify source remains AUDIO(9)
 -> stop PARTY
 -> verify clean stop
 -> verify source remains AUDIO(9)
```

Only after Gate B passes may Gate C inject the first controlled native PCM.

## Related evidence

```text
docs/worklog/2026-09-14-gateA-v5-physical-symbol-lookup.md
docs/worklog/2026-09-14-gateA-v5-procmem-closed-native-registry-pivot.md
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/airplay/HOST_CONTEXT_BRIDGE.md
```
