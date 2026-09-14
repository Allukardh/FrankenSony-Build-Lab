# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history. Old chats and Cherry/DeepSeek material are evidence only until independently reviewed and promoted here.

## Start here

1. [`docs/CANONICAL_STATE.md`](docs/CANONICAL_STATE.md) — exact current state and active gate.
2. [`docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md`](docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md) — approved M16.R.0260 design and offline gate.
3. [`docs/worklog/2026-09-14-gateA-v5-physical-pass.md`](docs/worklog/2026-09-14-gateA-v5-physical-pass.md) — final FunctionStatus Gate A physical acceptance.
4. [`docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md`](docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md) — final M16.R.0259 baseline acceptance.
5. [`diagnostics/xif-party-probe/REVERSE_NOTES.md`](diagnostics/xif-party-probe/REVERSE_NOTES.md) — current native PARTY/AudioIn reverse.
6. [`docs/ROADMAP.md`](docs/ROADMAP.md) — ordered workstream.
7. [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) — canonical evidence map.
8. [`docs/airplay/README.md`](docs/airplay/README.md) — AirPlay product requirements retained for 0261.
9. [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md) — evidence classes and engineering rules.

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

## Gate A — PHYSICAL PASS / CLOSED

Accepted Sony-native source guard:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

The earlier standalone-XIF model and `/proc/<pid>/mem` observation routes are CLOSED.

## Active work — M16.R.0260 CLI optimization

Gate B is **intentionally paused**, not failed or reopened. The approved active work is M16.R.0260:

```text
A. selective persistent Sony CLI usb_print visibility
B. deliberate FRANK_OMNI session mode
```

Operational model:

```text
normal login:
  bp2012somt80 -> native right 5 / boot

explicit elevation:
  omni -> native x_cli_passwd(6) dynamic challenge -> right 0 / FRANK_OMNI
  patched right 0 -> command classes 0..7

explicit downgrade:
  omni -> right 5 / boot
```

FRANK_OMNI is RAM/session-only. Right 5 remains the default. No persistent fast-init/NAND state is introduced.

No 0260 physical flash is authorized until the complete offline build/audit gate passes against the exact accepted 0259 `bdpprog`.

## AirPlay sequencing

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS and native 44.1 kHz is solved. The accepted product ingress target remains:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

AirPlay belongs only to manually selected **AUDIO**. No automatic source switching.

Gate B remains paused until 0260 is built, independently audited and physically accepted. AirPlay integration resumes afterward under M16.R.0261.

## Version policy

```text
M16.R.0258 -> clean-root development baseline
M16.R.0259 -> accepted reset-proof root + quiet Sony CLI baseline
M16.R.0260 -> selective usb_print + deliberate FRANK_OMNI
M16.R.0261 -> next expected AirPlay integration package after Gate B/C
```

## Resume rule

Read, in order:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-14-cli-access-rights-usb-print-frank-omni-0260-design.md
```

Then continue the 0260 offline gate. Do not revalidate 0259 or Gate A unless contradictory physical evidence appears. Do not resume Gate B until 0260 acceptance closes this deliberate pause.

## Operational boundary

ChatGPT may proceed autonomously with reversible/non-persistent engineering: reverse engineering, builds, documentation, hashes and read-only inspection. Explicit operator authorization is required before persistent/destructive changes to Frank such as firmware flashing, NAND/MTD/UBI writes or hardware modification.
