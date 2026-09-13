# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** this GitHub repository is the authoritative live state of the project. Google Drive is the archive/delivery channel for large binaries, firmware images, dumps and raw historical material. Old chats and Cherry/DeepSeek material are evidence only until independently reviewed and promoted here.

## Start here

1. [`docs/CANONICAL_STATE.md`](docs/CANONICAL_STATE.md) — exact current state and next physical gate.
2. [`docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md`](docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md) — current decisive checkpoint: quiet UART + live Sony CLI + M16.R.0259 candidate.
3. [`docs/worklog/`](docs/worklog/) — incremental checkpoints.
4. [`docs/ROADMAP.md`](docs/ROADMAP.md) — ordered workstream.
5. [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md) — evidence classes and engineering rules.
6. [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) — canonical evidence/artifact map.
7. [`docs/ARCHIVE_INDEX.md`](docs/ARCHIVE_INDEX.md) — historical ChatGPT/Cherry/Drive locations.
8. [`docs/airplay/README.md`](docs/airplay/README.md) — AirPlay product requirements.
9. [`docs/airplay/HISTORY.md`](docs/airplay/HISTORY.md) and [`docs/airplay/DECISIONS.md`](docs/airplay/DECISIONS.md) — validated AirPlay history/decisions.
10. [`docs/legacy/README.md`](docs/legacy/README.md) — quarantine policy for rejected legacy builds.

## Current physical state

Installed on Frank:

```text
M16.R.0258 r3
Sony M16.R.0257-derived runtime
persistent direct-root telnet TCP/23 = PHYSICAL PASS
```

Persistent project UART contract currently proved on hardware:

```text
NMS_OUTPUT = 1   -> quiet global/kernel/userspace UART
NMS_INPUT  = 0   -> Sony service-CLI RX remains enabled
DMS_OUTPUT = 0   -> untouched; not required by the normal-boot gate
```

Fresh reverse plus read-only RAM probes proved that, even while the normal TX path is suppressed:

```text
Ctrl+C                -> received
bp2012somt80           -> accepted
Command> state         -> entered
```

A RAM-only experiment then routed only `cli_boot_print_str()` through Sony `SerPrintStr -> /dev/drv_uart2`. Physical result:

```text
quiet normal operation              PASS
visible Command>                    PASS
visible setreg_rw response          PASS
former menu/UI/kernel flood absent  PASS
root telnet                         PASS
```

The earlier conclusion that `NMS_OUTPUT=1` killed the service CLI is superseded: RX remained alive; only its normal TX route was hidden.

## M16.R.0259 candidate

The next firmware is intentionally:

```text
M16.R.0258 r3 functionality
+ one ARM instruction replacement in bdpprog
  forcing only service-CLI boot text to Sony direct UART TX
```

No AirPlay integration is included yet.

Patch:

```text
bdpprog file offset 0x00F5E90C
01 00 00 0A   BEQ common_TX
     ->
00 00 A0 E1   NOP / MOV r0,r0
```

Reproducible tooling:

```text
patches/quiet-cli/
```

Offline candidate:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,057
SHA256  804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
MD5     b99a06a89e06d20dbec7832c1c2f87cc
```

Status:

```text
build/audit = OFFLINE PASS
real-device package acceptance = PENDING
```

M16.R.0259 becomes canonical production baseline only after normal installation, root/CLI/quietness verification and a true AC cold boot.

## Version policy

```text
M16.R.0258 -> clean-root physical baseline
M16.R.0259 -> clean-root + persistent quiet Sony service CLI
M16.R.0260 -> expected AirPlay integration after 0259 physical acceptance
```

## AirPlay product goal

Transport/Shairport Sync 5.5.1 is already runtime/physical PASS; native 44.1 kHz is solved.

Target architecture:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Source policy:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

AirPlay must be audible only when the user manually selects AUDIO; no automatic source switching. Gate A v5 resumes after M16.R.0259 physical acceptance.

## Repository layout

```text
.github/workflows/    reproducible builds and static audit gates
diagnostics/          narrow probes and reverse notes
patches/clean-baseline reproducible 0258 clean-root tooling
patches/quiet-cli/    reproducible 0259 quiet service-CLI tooling
runtime/              historical/bench runtime helpers
docs/                 canonical state, worklogs, roadmap and evidence
```

## Resume rule

Do **not** reconstruct the project from old chats first. Read this README, `docs/CANONICAL_STATE.md`, then the current decisive worklog. Consult archived chats/SQLite only when a specific evidence gap requires them.

When a gate is validated or killed, update GitHub before moving on.

## Operational boundary

ChatGPT may proceed autonomously with reversible/non-persistent engineering work: reverse engineering, builds, documentation, hashes, read-only inspection and narrow RAM probes. Explicit operator authorization is required before persistent/destructive changes to Frank such as firmware flashing, NAND/MTD/UBI writes or hardware modification.
