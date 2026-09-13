# 2026-09-13 — Preserve Sony service CLI while restoring quiet UART

## Scope

Strategic checkpoint and first authorized Sony-native persistent repair after physical `setreg_rw` validation.

No raw MTD write was used.

## New physical readback

Operator executed:

```text
setreg_rw r D_DIAG_MODE
```

Physical result:

```text
u4DevId = 24
u8Offset = 0x149
u4MemLen = 0x1
D_DIAG_MODE = 0xFF
```

This matches the independent current raw fast-init dump and completes physical validation of the named `D_DIAG_MODE` mapping.

## JL319 vs D_DIAG_MODE — do not conflate

Historical project evidence was re-read.

`JL319` is the physical `P183/GPIO4` sampled by ARM2 as the hardware `diag pin`. A 4.7 kΩ strap from CN301 P1 to JL319 was previously tested. Two captured boots reported:

```text
upg pin=1, diag pin=1
normal boot mode!
```

The line later measured LOW because it is driven after the sampling point. Therefore the physical `diag pin` strap and persistent `D_DIAG_MODE` at fast-init `+0x149` are related service concepts but are not the same state mechanism. Do not infer a `D_DIAG_MODE` write solely from the electrical state of JL319.

## Fast-init restoration scope correction

Canonical pre-DeepSeek vs current differs by 205 logical bytes in the Sony-managed 0x420 record, mirrored once. Those bytes are not a restoration checklist.

Evidence already proves Sony normally reads, writes, synchronizes and evolves fields inside this record. A recent operator factory reset may plausibly explain part of the current-vs-historical configuration delta, but no exact per-byte reset provenance is proved.

Therefore the goal is NOT:

```text
current fast-init == historical backup byte-for-byte
```

The goal is:

```text
remove only understood harmful/legacy behavior
preserve legitimate current Sony configuration
preserve useful intentional project access
```

Unknown or lifecycle-managed deltas remain untouched.

## Console distinction recovered from historical dossier

The old project explicitly defined separate milestones:

```text
A — Sony bdpprog service CLI: Command>
B — U-Boot console: mt8561_base #
C — Linux shell/root
```

The current UART path:

```text
Ctrl+C
Password
CLI is ON
Command>
```

is the Sony/bdpprog service CLI, not the U-Boot `mt8561_base #` prompt that was historically sought as a bootloader console.

Nevertheless the current service CLI is materially useful: `setreg_rw` already provides safe Sony-native access to persistent registry state, and additional service commands can be explored read-only when needed.

## Key architectural opportunity: output and input gates are separable

The already-proved U-Boot -> kernel chain is:

```text
fast_init +0x143 NMS_OUTPUT == 1 -> kernel flag bit0 = 1 -> disable log
fast_init +0x144 NMS_INPUT  == 1 -> kernel flag bit1 = 1 -> disable CLI input
```

Before repair:

```text
NMS_OUTPUT = 0 -> verbose log enabled
NMS_INPUT  = 0 -> service CLI input enabled
```

Historical pre-DeepSeek:

```text
NMS_OUTPUT = 1 -> log disabled
NMS_INPUT  = 1 -> CLI input disabled
```

A deliberate project state is therefore technically possible:

```text
NMS_OUTPUT = 1 -> quiet UART
NMS_INPUT  = 0 -> preserve Ctrl+C/service CLI input
```

## Help-screen discovery and runtime `log_stop` test

Pressing Enter at `Command>` displayed a Sony service-command help list including:

```text
setreg_rw():    Registry Read/Write
fact_init():    Factory Initialize
system_info():  System Information
view_errorlog(): Display ErrorLog
log_stop():     LOG not output
log_stop_fn():  LOG not output Finish
cmd():          Sircs Command
cmdv():         Sircs Command for BDV
```

`log_stop` was tested before any persistent write. It did **not** stop the continuing UART flood. Therefore it is not the global boot/runtime logging gate responsible for the abnormal avalanche; it likely controls a narrower logger/path. This does not contradict the separately proved U-Boot/kernel global gate.

`log_stop_fn` was then used to return that local logger control to its prior state.

## First authorized native persistent repair — PHYSICAL WRITE PASS

Operator explicitly authorized the minimal native repair. Strategy was reduced further: change only `NMS_OUTPUT`, because normal-boot causal code uses `+0x143` for the log-disable bit and preserving `NMS_INPUT=0` is desirable for service CLI access.

Executed:

```text
setreg_rw w NMS_OUTPUT 1
```

Sony-native persistence output showed:

```text
Write NMS_OUTPUT to 0x1

[nand part read-1]
u4DevId = 24
u8Offset = 0x0
u4MemLen = 0x420

[nand part write-1]
u4DevId = 24
u8Offset = 0x0
u4MemLen = 0x420

[nand part write-1]
u4DevId = 24
u8Offset = 0x100000
u4MemLen = 0x420
```

This is important: the native Sony registry writer updates the managed `0x420` configuration record and mirrors it to the second copy at `+0x100000`. It does not behave like a raw one-byte `dd`. This is exactly why the project chose the native path.

Immediate native readback:

```text
NMS_OUTPUT
  u4DevId = 24
  u8Offset = 0x143
  u4MemLen = 0x1
  value = 0x01

NMS_INPUT
  u4DevId = 24
  u8Offset = 0x144
  u4MemLen = 0x1
  value = 0x00

DMS_OUTPUT
  u4DevId = 24
  u8Offset = 0x142
  u4MemLen = 0x1
  value = 0x00
```

Classification:

```text
NMS_OUTPUT 0 -> 1   = PHYSICAL WRITE PASS
NMS_INPUT remains 0 = PASS / preserved intentionally
DMS_OUTPUT remains 0 = PASS / untouched
raw MTD writes       = NONE
```

## Current pre-cold-boot target state

```text
DMS_OUTPUT = 0
NMS_OUTPUT = 1
NMS_INPUT  = 0
```

Only one logical register was intentionally changed.

## Registers explicitly excluded from this repair

Do not alter merely to match the old backup:

```text
DMS_OUTPUT       current 0
D_DIAG_MODE      current FF
D_USB_CLI_FLAG   current FF
FORCE_UPG        current 00
other 0x420 deltas
```

Those fields have separate semantics and/or may reflect normal lifecycle/reset/service state. They are not required to explain the normal-boot UART flood.

## Next physical gate — true cold-boot acceptance

The write has not yet been cold-boot validated.

Acceptance target:

```text
UART boot/userspace flood      = quiet / original-like
Ctrl+C service input           = still available
Password -> Command>           = PASS if output remains visible
Direct-root telnet TCP/23      = PASS
Sony normal UI/runtime         = PASS
Cold boot                      = PASS
```

If `NMS_OUTPUT=1` suppresses the visible service prompt as well as background logs, do not type credentials blindly. Preserve the result as evidence and use root telnet for recovery/reassessment.

Only after this cold-boot test should the project-enhanced baseline be accepted or the strategy revised.

## Safety state

```text
persistent writes performed = 1 logical registry write
register changed            = NMS_OUTPUT only
raw MTD writes              = NONE
cold-boot acceptance        = PENDING
```
