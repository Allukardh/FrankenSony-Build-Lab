# Sony CLI access / FRANK_OMNI

## Current production model

The accepted service credential remains:

```text
bp2012somt80 -> native right5 / boot
```

M16.R.0260 FINAL makes the reclassified `omni` command available in right5 and right0:

```text
right5 / boot       --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

There is **no second password, no UTC challenge and no host-side calculator** in the final design.

The final handler patch deliberately replaces only:

```text
VA       0x00F7DB74
file off 0x00F75B74
F3 AD FF EB   BL x_cli_passwd(6)
00 00 A0 E3   MOV r0,#0
```

The native Sony success path already treats zero as success, executes `SUBS r4,r0,#0`, stores right0 and prints through `usb_print`.

The same handler's right0 path remains the immediate downgrade to right5.

## Command visibility

`whoami` and `omni` are class5 in 0260. Under the patched ACL, class5 is reachable only from right5 and FRANK_OMNI/right0.

FRANK_OMNI right0 is universal for classes0..7. Other rights retain stock semantics.

## Output model

Normal CLI output is selectively direct:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd<0     -> SerPrintStr
```

Global diagnostics remain quiet. For a service command whose response still uses `d_diag_printf`:

```text
log_stop
<command>
log_stop_fn
```

This temporarily enables the diagnostic-direct route; it does not restore the former global UART flood.

## Superseded dynamic-password research

The earlier reverse of `x_cli_passwd(6)`, its UTC formula and Sony `~ciphertext` remains historical reverse evidence in Git history/raw Chat 08, but it is not part of final 0260 operation or acceptance. The old `frank_cli_access_calc.py` helper has therefore been removed from the active tree to avoid accidental use.
