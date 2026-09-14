# Frank roadmap

## Priority 0 — M16.R.0259 reset-proof baseline — CLOSED / PHYSICAL PASS

Historical accepted predecessor:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival remain the inherited reset-proof foundation.

## Priority 1 — M16.R.0260 selective CLI + FRANK_OMNI — CLOSED / PHYSICAL PASS

Accepted corrected same-version artifact:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted model:

```text
bp2012somt80 -> right5 / boot
omni         -> right0 / FRANK_OMNI immediately
omni         -> right5 / boot immediately
```

Physical toggle/whoami sequence passed. No second OMNI password, timestamp challenge or helper. `usb_print` remains selectively persistent; `d_diag_printf` remains normally quiet.

Post-login note: an immediate first `whoami` can race a short settling window. A second `whoami` before any `omni` returns `boot`; `omni` works as first command; waiting >5 seconds makes the first `whoami` return `boot`. Treat this as timing/settling, not an ACL defect.

The physically failed first 0260 artifact remains superseded:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
DO NOT USE
```

## Priority 2 — AirPlay Classic native integration — ACTIVE NEXT

Gate A is already CLOSED/PASS:

```text
FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

Product source policy was updated on 2026-09-14:

```text
AirPlay activation -> automatically select AUDIO(9)
```

Manual-only source selection is superseded.

### Gate B1 — PARTY lifecycle, zero PCM

Resume from the accepted 0260 baseline. First close read-only OMNI visibility of the hierarchical playback/PARTY tree, then run:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz configuration
 -> start native PARTY lifecycle
 -> verify state/source
 -> stop PARTY
 -> verify clean stop/source
```

AUDIO remains manually selected for B1 only so PARTY behavior is isolated from source-control behavior.

### Gate B2 — automatic source control, zero PCM

After B1 passes:

```text
start from non-AUDIO function
 -> invoke audited Sony-native function-switch path
 -> require FunctionStatus -> AUDIO(9)
 -> validate manual-override semantics
```

Static candidate under reverse:

```text
func_switch [type]
 -> d_ifcon_set_target_function(value)
```

Physical proof is required before production use.

### Gate C — first native PCM

Only after B1 and B2 pass, feed the first controlled PARTY LPCM 16-bit stereo / 44.1 kHz stream and validate SOUND EFFECT, speaker distribution, source isolation, stop/flush and stale-audio behavior.

Expected version sequence:

```text
0259 -> historical accepted reset-proof baseline
0260 -> accepted physical selective usb_print + FRANK_OMNI baseline
0261 -> AirPlay integration after Gate B1/B2/C
```

## Later priorities

After AirPlay Classic, independently evaluate remaining legacy features, then AirPlay 2, then other justified modern media/network features. Do not import old Cherry/DeepSeek builds wholesale.
