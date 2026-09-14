# Frank roadmap

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED / PHYSICAL PASS

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival remain accepted.

## Priority 1 — M16.R.0260 selective CLI + FRANK_OMNI — CORRECTIVE PHYSICAL ACCEPTANCE NEXT

The first 0260 artifact passed offline audit but **failed physically** after successful `omni` elevation because an earlier `_search_tbl()` access filter remained stock.

Superseded physical-fail artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
DO NOT USE
```

Corrected same-version replacement:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Corrective delta vs physically tested failed 0260 `bdpprog`:

```text
file 0x00F76A08..0x00F76A27 only
32 bytes
```

Both search ACL paths now grant right0 classes0..7 while preserving native semantics for rights1..7.

Intended model remains:

```text
bp2012somt80 -> right5 / boot
omni         -> right0 / FRANK_OMNI immediately
omni         -> right5 / boot immediately
```

No second OMNI password, timestamp challenge or helper. `usb_print` remains selectively persistent; `d_diag_printf` remains normally quiet.

Corrective offline gate:

```text
clean-room bdpprog from accepted 0259       PASS
rootfs A/B                                  PASS
4.bin A/B                                   PASS
package A/B                                 PASS
both ACL paths audited                      PASS
independent corrective audit                PASS
physical acceptance                         PENDING
```

## Priority 2 — corrected 0260 physical acceptance

Run only:

```text
boot -> telnet -> Ctrl+C -> bp2012somt80
whoami -> boot
omni
whoami -> FRANK_OMNI
omni
whoami -> boot
```

Do not mix PARTY/PCM into this gate.

## Priority 3 — AirPlay Classic native integration — PAUSED

Gate A is already CLOSED/PASS:

```text
FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

After corrected 0260 physical acceptance, resume Gate B exactly where paused. Gate B contains zero PCM; Gate C is the first controlled native PCM gate.

Version sequence remains:

```text
0259 -> accepted reset-proof baseline
0260 -> selective usb_print + immediate-toggle FRANK_OMNI; same version until physical PASS
0261 -> AirPlay integration after Gate B/C
```

## Later priorities

After AirPlay Classic, independently evaluate remaining legacy features, then AirPlay 2, then other justified modern media/network features. Do not import old Cherry/DeepSeek builds wholesale.
