# Frank roadmap

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED / PHYSICAL PASS

Canonical accepted updater:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival are all accepted. Do not reopen this workstream without contradictory physical evidence.

## Priority 1 — M16.R.0260 selective CLI + FRANK_OMNI — OFFLINE CLOSED / PHYSICAL ACCEPTANCE NEXT

Final artifact:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107,024,610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Final model:

```text
bp2012somt80 -> right5 / boot
omni         -> right0 / FRANK_OMNI immediately
omni         -> right5 / boot immediately
```

No second OMNI password, timestamp challenge or helper. `usb_print` remains selectively persistent through `SerPrintStr`; `d_diag_printf` remains normally quiet and can be exposed temporarily with `log_stop` / `log_stop_fn`.

Offline gate:

```text
clean-room A/B       PASS
independent audit    PASS
physical acceptance PENDING
```

The previous SHA256 `36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef` candidate is superseded and must not be flashed.

## Priority 2 — 0260 physical acceptance

Run only the firmware-acceptance sequence: boot, telnet, Ctrl+C, `bp2012somt80`, `whoami`, `omni`, `whoami`, `omni`, `whoami`. Do not mix PARTY/PCM into this gate.

## Priority 3 — AirPlay Classic native integration — PAUSED

Gate A is already CLOSED/PASS:

```text
FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

After 0260 physical acceptance, resume Gate B exactly where paused:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz configuration
 -> start native PARTY lifecycle
 -> verify state/source
 -> stop PARTY
 -> verify clean stop/source
```

Gate B contains zero PCM. Gate C is the first controlled native PCM gate.

Expected package sequence:

```text
0259 -> accepted reset-proof baseline
0260 -> selective usb_print + immediate-toggle FRANK_OMNI
0261 -> expected AirPlay integration after Gate B/C
```

## Later priorities

After AirPlay Classic, independently evaluate remaining legacy features, then AirPlay 2, then other justified modern media/network features. Do not import old Cherry/DeepSeek builds wholesale.
