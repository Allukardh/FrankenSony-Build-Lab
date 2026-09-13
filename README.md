# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** this GitHub repository is the authoritative live state of the project. Google Drive is the archive/delivery channel for large binaries, firmware images, dumps and raw historical material. Old chats and Cherry/DeepSeek material are evidence only until independently reviewed and promoted here.

## Start here

1. [`docs/CANONICAL_STATE.md`](docs/CANONICAL_STATE.md) — exact current state and active gate.
2. [`docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md`](docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md) — final M16.R.0259 physical acceptance, including Factory Init survival.
3. [`docs/worklog/2026-09-12-gateA-runtime.md`](docs/worklog/2026-09-12-gateA-runtime.md) — Gate A v1-v4 history and native-host architecture pivot used by v5.
4. [`docs/ROADMAP.md`](docs/ROADMAP.md) — ordered workstream.
5. [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) — canonical evidence/artifact map.
6. [`docs/airplay/README.md`](docs/airplay/README.md) — AirPlay product requirements.
7. [`docs/airplay/HISTORY.md`](docs/airplay/HISTORY.md) and [`docs/airplay/DECISIONS.md`](docs/airplay/DECISIONS.md) — validated AirPlay history/decisions.
8. [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md) — evidence classes and engineering rules.
9. [`docs/ARCHIVE_INDEX.md`](docs/ARCHIVE_INDEX.md) — historical ChatGPT/Cherry/Drive locations.
10. [`docs/legacy/README.md`](docs/legacy/README.md) — quarantine policy for rejected legacy builds.

## Current physical baseline — M16.R.0259

Installed and physically accepted on Frank:

```text
M16.R.0259 reset-proof baseline
Sony M16.R.0257-derived runtime
persistent direct-root telnet TCP/23
quiet global UART
persistent Sony service CLI via Ctrl+C/password/Command>
```

Canonical package:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Physical acceptance:

```text
normal update/boot                   PASS
true AC cold boot                    PASS
true Sony Factory Init               PASS
post-reset AC cold boot              PASS
TCP/23 -> direct root #              PASS
Ctrl+C -> Password:                  PASS
bp2012somt80 -> Command>             PASS
service-command responses            PASS
former kernel/UI/menu flood          ABSENT
manual NMS repair after reset        NOT REQUIRED
```

The clean-baseline/UART/service-access workstream is therefore **CLOSED**.

## Why 0259 survives Factory Init

M16.R.0259 persists three independent service-access properties in firmware:

```text
1. direct-root telnet
2. global UART log forced OFF in the kernel
3. Sony service-CLI RX forced ON in the kernel + CLI TX routed directly through /dev/drv_uart2
```

Kernel policy patches:

```text
VA 0xC0008734
ANDS r2,r3,#1 -> MOVS r2,#1
=> force existing disable-log path

VA 0xC000875C
TST r3,#2 -> TST r3,#0
=> force existing enable-CLI-input path
```

`bdpprog` CLI-TX patch:

```text
file offset 0x00F5E90C
01 00 00 0A -> 00 00 A0 E1
=> cli_boot_print_str always reaches SerPrintStr -> /dev/drv_uart2
```

The firmware does not need to repair or overwrite Sony `NMS_OUTPUT/NMS_INPUT` after a Factory Init. This was physically proved by the Factory Init acceptance test.

Reproducible tooling:

```text
patches/quiet-cli/
```

The earlier CLI-TX-only 0259 package (`SHA256 804886a0...`) is superseded and must not be flashed.

## Version policy

```text
M16.R.0258 -> clean-root development baseline
M16.R.0259 -> accepted reset-proof root + quiet Sony service CLI baseline
M16.R.0260 -> expected first AirPlay product integration, subject to Gate A/B/C results
```

## Active work — AirPlay Gate A v5

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS and native 44.1 kHz is solved.

Accepted product target:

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

AirPlay must be audible only when the user manually selects AUDIO; no automatic source switching.

Gate A v1-v4 are closed historical diagnostics. v4 proved that an independent `libX2.so` process cannot safely reproduce Sony's initialized host context and triggered the pivot to a native `bdpprog` surface.

**Gate A v5 is now ACTIVE and UNBLOCKED.** It is intentionally read-only:

```text
TV selected manually    -> observe FunctionStatus, expected 4
AUDIO selected manually -> observe FunctionStatus, expected 9
```

No PARTY lifecycle, PCM injection, source switching or XIF emulation belongs in Gate A v5.

After Gate A v5 closes source semantics, continue to Gate B PARTY lifecycle/source isolation and then Gate C first native PCM.

## Repository layout

```text
.github/workflows/      reproducible builds and static audit gates
diagnostics/            narrow probes and reverse notes
patches/clean-baseline/ reproducible 0258 clean-root tooling
patches/quiet-cli/      reproducible reset-proof 0259 tooling
runtime/                historical/bench runtime helpers
docs/                   canonical state, worklogs, roadmap and evidence
```

## Resume rule

Do **not** reconstruct the project from old chats first. Read, in order:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
docs/worklog/2026-09-12-gateA-runtime.md
```

Then resume **Gate A v5**. Do not spend the next session revalidating the accepted 0259 baseline unless contradictory physical evidence appears.

## Operational boundary

ChatGPT may proceed autonomously with reversible/non-persistent engineering work: reverse engineering, builds, documentation, hashes, read-only inspection and narrow RAM probes. Explicit operator authorization is required before persistent/destructive changes to Frank such as firmware flashing, NAND/MTD/UBI writes or hardware modification.
