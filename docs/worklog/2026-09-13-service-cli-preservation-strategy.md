# 2026-09-13 — Preserve Sony service CLI while restoring quiet UART

## Scope

Read-only strategic checkpoint after physical `setreg_rw` validation. No persistent write was performed on Frank in this gate.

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

Current:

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

`DMS_OUTPUT` is also currently `0` vs historical `1` and is an output-control register directly mutated in the DeepSeek sequence. Candidate quiet-output target is therefore:

```text
DMS_OUTPUT = 1
NMS_OUTPUT = 1
NMS_INPUT  = 0   # intentionally preserve Sony service CLI
```

This is a PROJECT-ENHANCED baseline, not a byte-identical historical baseline.

## Registers explicitly excluded from the proposed quiet-output repair for now

Do not alter merely to match the old backup:

```text
D_DIAG_MODE      current FF
D_USB_CLI_FLAG   current FF
FORCE_UPG        current 00
other 0x420 deltas
```

Those fields have separate semantics and may reflect normal lifecycle/reset/service state. They are not required to explain the UART flood.

## Proposed acceptance target

If the operator later explicitly authorizes the minimal native repair, acceptance should test:

```text
UART boot/userspace flood      = quiet / original-like
Ctrl+C service input           = still available
Password -> Command>           = PASS
direct-root telnet TCP/23      = PASS
Sony normal UI/runtime         = PASS
cold boot                      = PASS
```

Only then should this project-enhanced baseline be canonized and AirPlay Gate A v5 resume.

## Safety state

```text
persistent writes performed = NONE
raw MTD writes             = NONE
candidate native target    = DMS_OUTPUT=1, NMS_OUTPUT=1, NMS_INPUT=0
operator authorization     = NOT YET GIVEN
```
