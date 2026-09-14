# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history. Old chats and Cherry/DeepSeek material are evidence only until independently reviewed and promoted here.

## Start here

1. [`docs/CANONICAL_STATE.md`](docs/CANONICAL_STATE.md) — exact current state and active gate.
2. [`docs/worklog/2026-09-14-gateA-v5-physical-pass.md`](docs/worklog/2026-09-14-gateA-v5-physical-pass.md) — final FunctionStatus Gate A physical acceptance.
3. [`docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md`](docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md) — final M16.R.0259 baseline acceptance.
4. [`diagnostics/xif-party-probe/REVERSE_NOTES.md`](diagnostics/xif-party-probe/REVERSE_NOTES.md) — current native PARTY/AudioIn reverse.
5. [`docs/ROADMAP.md`](docs/ROADMAP.md) — ordered workstream.
6. [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) — canonical evidence map.
7. [`docs/airplay/README.md`](docs/airplay/README.md) — AirPlay product requirements.
8. [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md) — evidence classes and engineering rules.

## Current physical baseline — M16.R.0259

Installed and physically accepted:

```text
M16.R.0259 reset-proof baseline
Sony M16.R.0257-derived runtime
persistent direct-root telnet TCP/23
quiet global UART
persistent Sony service CLI via Ctrl+C/password/Command>
true AC cold boot PASS
true Sony Factory Init survival PASS
```

Canonical package:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

The clean-baseline/UART/service-access workstream is **CLOSED**.

## Accepted AirPlay architecture

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS and native 44.1 kHz is solved.

Product ingress target:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

AirPlay belongs only to manually selected **AUDIO**. No automatic source switching.

## Gate A — PHYSICAL PASS / CLOSED

The accepted Sony-native source guard is:

```text
registry ID 95 = FUNCTION_OF_SYSCON
```

Physical observations on the real Frank:

```text
TV selected manually     -> FUNCTION_OF_SYSCON: 0x04 -> PASS
AUDIO selected manually  -> FUNCTION_OF_SYSCON: 0x09 -> PASS
```

Therefore:

```text
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

The earlier standalone-XIF model and `/proc/<pid>/mem` observation routes are CLOSED.

## Active work — Gate B

**Gate B = native PARTY lifecycle/source isolation, zero PCM.**

Target sequence:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz configuration
 -> start native PARTY lifecycle
 -> verify state
 -> verify source still AUDIO(9)
 -> stop PARTY
 -> verify clean stop
 -> verify source still AUDIO(9)
```

Preferred control surface is the native in-process Sony playback CLI. Exact syntax/arguments and expected state transitions must be audited before any physical PARTY execution.

Gate C first native PCM remains **BLOCKED** until Gate B passes.

## Version policy

```text
M16.R.0258 -> clean-root development baseline
M16.R.0259 -> accepted reset-proof root + quiet Sony CLI baseline
M16.R.0260 -> expected first AirPlay product integration, subject to Gate B/C results
```

## Resume rule

Read, in order:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/ROADMAP.md
```

Then resume **Gate B**. Do not revalidate 0259 or Gate A unless contradictory physical evidence appears.

## Operational boundary

ChatGPT may proceed autonomously with reversible/non-persistent engineering: reverse engineering, builds, documentation, hashes and read-only inspection. Explicit operator authorization is required before persistent/destructive changes to Frank such as firmware flashing, NAND/MTD/UBI writes or hardware modification.
