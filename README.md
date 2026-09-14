# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub `main` is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history. Old chats and Cherry/DeepSeek material are evidence only until independently reviewed and promoted here.

## Start here

1. [`docs/CANONICAL_STATE.md`](docs/CANONICAL_STATE.md) — exact current state and active physical gate.
2. [`docs/worklog/2026-09-14-m16r0260-final-offline-pass.md`](docs/worklog/2026-09-14-m16r0260-final-offline-pass.md) — final 0260 build, hashes, independent audit and acceptance sequence.
3. [`patches/cli-omni/README.md`](patches/cli-omni/README.md) — reproducible 0259 -> 0260 build chain.
4. [`docs/worklog/2026-09-14-gateA-v5-physical-pass.md`](docs/worklog/2026-09-14-gateA-v5-physical-pass.md) — FunctionStatus Gate A physical acceptance.
5. [`docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md`](docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md) — accepted 0259 baseline.
6. [`docs/ROADMAP.md`](docs/ROADMAP.md) — ordered workstream.
7. [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) — canonical evidence map.

## Installed physical baseline

The device is still physically running the accepted **M16.R.0259** reset-proof baseline:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

0259 physical state remains CLOSED/PASS: persistent root telnet, quiet UART, persistent Sony service CLI, true AC cold boot and true Sony Factory Init survival.

## M16.R.0260 FINAL — OFFLINE PASS / PHYSICAL ACCEPTANCE NEXT

The final 0260 package has completed clean-room A/B rebuild and independent offline audit. It is authorized for the next physical acceptance test; it is **not yet a physically accepted baseline** until installed and tested on Frank.

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107,024,610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Final 0260 behavior:

```text
normal login:
  Ctrl+C -> bp2012somt80 -> right5 / boot

normal CLI output:
  cli_boot_print_str -> SerPrintStr
  usb_print fd<0     -> SerPrintStr
  global debug flood remains OFF

explicit elevation:
  omni -> right0 / FRANK_OMNI immediately
  no second password
  no timestamp challenge
  no host helper

explicit downgrade:
  omni -> right5 / boot immediately
```

`FRANK_OMNI` is RAM/session-only. Right5 remains the default. No fast-init/NAND state is introduced.

The previously generated candidate with SHA256 `36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef` is **SUPERSEDED / DO NOT FLASH**.

## Diagnostic-output policy

`d_diag_printf` stays globally quiet. If a specific service command needs the broader diagnostic route:

```text
log_stop
<diagnostic command>
log_stop_fn
```

This does not re-enable the former kernel/UI/playback flood and does not remove `Command>` on the accepted 0259/0260 CLI-TX architecture.

## AirPlay sequencing

Gate A is **PHYSICAL PASS / CLOSED**:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = FunctionStatus 4
AUDIO = FunctionStatus 9
```

Gate B remains intentionally paused until 0260 physical acceptance is recorded. AirPlay then resumes in Chat 09 / M16.R.0261 planning using the accepted native target:

```text
AirPlay/Shairport PCM -> PB_MEDIA_AUDIO_PARTY = 29 -> AudioIn PARTY -> CFA/MPC -> Sony DSP/SOUND EFFECT -> speakers
```

No PARTY/PCM test belongs in the 0260 firmware-acceptance pass itself.

## Resume rule

Read:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-14-m16r0260-final-offline-pass.md
```

Then perform only the 0260 physical acceptance sequence. Do not rebuild the dynamic-password route; it is deliberately superseded.
