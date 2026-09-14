# M16.R.0260 design — selective `usb_print` + deliberate FRANK_OMNI

**Date:** 2026-09-14  
**Status:** STATIC REVERSE / DESIGN PASS — BUILD NOT STARTED  
**Physical baseline:** accepted M16.R.0259 reset-proof firmware  
**Decision:** M16.R.0260 is reassigned from AirPlay integration to this CLI optimization. AirPlay package work moves to M16.R.0261 after 0260 acceptance.

## 1. Scope and non-goals

The accepted 0259 baseline remains unchanged on Frank. This study does **not** authorize or perform a 0260 build/flash.

0260 has two narrowly defined goals:

```text
A. make Sony CLI `usb_print()` output persistently visible without re-enabling global diagnostics
B. add an explicit, temporary FRANK_OMNI mode that can execute command classes 0..7
```

Normal operation must remain:

```text
Ctrl+C -> normal Sony authentication
bp2012somt80 -> native right 5 / boot
quiet global UART
root telnet unchanged
```

FRANK_OMNI must never become the default right.

## 2. Source identity used for reverse

Official Sony M16.R.0257 `bdpprog`:

```text
size    25,946,932
SHA256  4e6f37bf724fb39a55e7a0c8e642b479f5d899ba871cca2d1505c0a2d571a1b8
MD5     d8be7d03760d3fdf8b85c08fb50ad163
ELF     32-bit ARM EABI5, non-PIE
```

Accepted running 0259 `bdpprog`:

```text
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

The 0260 build must start from the **accepted 0259 package**, not from the official binary. All candidate preimages below must be revalidated against that exact 0259 `bdpprog` before patching.

## 3. Correct native Sony access-right model

The right-name pointer table at VA `0x016EE308` resolves exactly to:

```text
0 supervisor
1 admin
2 guest
3 factory
4 diag
5 boot
6 cec
7 driver
```

This corrects earlier informal descriptions. In particular, right/class 7 is **not** a universal superuser right.

The decisive parser ACL is `_search_tbl()` around VA `0x00F7EC50`.

Native execution matrix:

| Current right | Accepted command classes |
|---:|---|
| 0 supervisor | 0, 1, 2, 3, 7 |
| 1 admin | 1, 2, 3, 7 |
| 2 guest | 2, 3, 7 |
| 3 factory | 3, 7 |
| 4 diag | 4 only |
| 5 boot | 5 only |
| 6 cec | 6, 7 |
| 7 driver | 7 only |

The generic 0/1/2/3/7 path implements:

```text
command_class >= current_right
AND command_class NOT IN {4,5,6}
```

Rights 4, 5 and 6 are special silos handled before that generic block.

Consequences:

- right 0 is the broadest *general* Sony right, but it still cannot execute classes 4/5/6;
- no stock Sony right covers all classes 0..7;
- current `bp2012somt80` login really is native **right 5 / boot** and therefore class-5-only;
- stock `whoami` is class 7, so it is **not natively callable from right 5**. An earlier suggestion that it should be callable under right 5 is superseded by this exact ACL reverse.

## 4. Native authentication routes

The main CLI authentication path contains fixed credentials:

```text
bp2012somt80 -> right 5 / boot
barscan      -> right 2 / guest
diag         -> right 4 / diag
bddbgmode    -> right 6 / cec
```

It also computes time-derived password values through `calc_password()`.

Two root-table commands provide native right changes:

```text
whoami   class 7 -> prints current right name
suadmin  class 7 -> x_cli_passwd(5) -> right 1
sumtk    class 7 -> x_cli_passwd(6) -> right 0
```

However `suadmin` and `sumtk` both explicitly reject current rights 4, 5 and 6. Therefore the current right-5 session cannot natively use `sumtk`, even if its password is known.

## 5. `x_cli_sup_parser()` is not OMNI

`x_cli_sup_parser @ 0x00F675A0` does:

```text
save current e_access_right
SetAccessRight(0)
cli_parser(command)
restore previous right
```

That is a temporary native supervisor parser, but stock right 0 still excludes classes 4/5/6. It is not a universal bypass.

## 6. Why some CLI text is invisible in accepted 0259

`usb_print @ 0x00F664B8` uses global CLI fd `0x018C7A3C`.

Stock behavior:

```text
fd >= 0:
  x_vsnprintf -> 4096-byte buffer @ 0x01B85FA4 -> write(fd,...)

fd < 0:
  vdbg_printf(0, fmt, va_list)
```

Accepted 0259 intentionally suppresses the global normal/debug output route. Therefore the `fd < 0` fallback can disappear even though dedicated `cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2` remains visible.

This is exactly why the normal Password/Command framework is visible while some `usb_print()` material, such as the time line used by dynamic password logic, is not.

A direct-call audit of the official image found **125 direct calls to `usb_print()`**, all in CLI/auth/parser regions, grouped under functions such as:

```text
linux_cli_init
HAL_GET_CLI_INPUT
set_input_mode
cli_get_* input helpers
x_cli_parser / x_cli_sup_parser
cli_check_input
password/authentication logic
x_cli_passwd
CLI debug-level helpers
cli_alias / cli_parser
_diagCheckSubKeyCmd
```

No direct call was found in the general playback/UI/kernel logging paths that caused the historical UART flood.

Important boundary: `usb_print` is **not** the same thing as `d_diag_printf`. Making `usb_print` visible does not intentionally enable general diagnostics. Some service handlers whose result is emitted through `d_diag_printf` may still require temporary `log_stop` / `log_stop_fn` for observation.

## 7. Preferred 0260 `usb_print` design — no code cave required

Do **not** enable `vdbg_printf` globally and do **not** enable diagnostic-direct globally.

Preferred implementation rewrites only `usb_print()` in its existing footprint:

```text
always format fmt/va_list into the existing 4096-byte buffer

if CLI fd >= 0:
    write(fd, buffer, strlen(buffer))     # preserve original USB/FD behavior
else:
    SerPrintStr(buffer)                   # dedicated Sony UART escape route
```

The original function occupies:

```text
VA 0x00F664B8 .. 0x00F6652B
size 0x74 = 116 bytes
```

An ARMv6 proof-of-fit implementation of the replacement body requires **92 bytes** and can reuse the original literal words at:

```text
0x00F66524 -> 0x018C7A3C  CLI fd global
0x00F66528 -> 0x01B85FA4  4096-byte formatting buffer
```

Therefore no new executable code cave is required. The following function at `0x00F6652C` need not move or be touched.

Expected 0260 result:

```text
CLI framework/auth/listing text visible persistently
USB/FD CLI route preserved when fd is live
global kernel/UI/playback diagnostic flood still OFF
d_diag_printf still separate
```

## 8. Native `sumtk` challenge reverse

`sumtk` calls:

```text
x_cli_passwd(6)
```

`x_cli_passwd` captures UTC once, formats:

```text
%02d/%02d/%04d %02d:%02d:%02d *
Password:
```

and computes the response before waiting for input. There is therefore no seconds-race after the challenge is displayed; the captured timestamp remains the basis for that prompt.

For password index 6, `calc_password()` builds the 32-bit value:

```text
0x40000000
| (month  % 10)
| ((day   % 10) << 4)
| (((year / 100) % 10) << 8)
| ((year  % 10) << 12)
| ((hour   % 10) << 16)
| ((minute % 10) << 20)
| ((second % 10) << 24)
```

`x_cli_passwd` does not accept that raw hex text directly. It requires input beginning with `~`, applies Sony `cli_decrypt_cmd()`, then parses the decrypted result as base-16.

The cipher path has been statically reconstructed sufficiently to build a deterministic host-side helper in the next chat:

```text
printed UTC challenge
 -> calculate index-6 32-bit hex value
 -> invert Sony CLI transform
 -> output printable alphanumeric ~ciphertext
```

The reconstructed encoder/decryptor was round-trip tested over 10,000 randomized timestamps with no failure. The production helper still must be independently audited before physical use.

## 9. Approved deliberate FRANK_OMNI model

Product rule:

```text
normal session:
  bp2012somt80 -> native right 5 / boot

explicit operator action:
  omni
  -> native dynamic x_cli_passwd(6) challenge
  -> successful response
  -> right 0
  -> Frank-enhanced ACL makes right 0 universal

explicit operator action again:
  omni
  -> return immediately to right 5 / boot
```

FRANK_OMNI is RAM/session state only. It is not written to fast-init/NAND and is not made the boot default.

### 9.1 Command-table patch

Native root-table `sumtk` record starts at file offset:

```text
0x018B7D78
```

Its access-right word:

```text
file offset 0x018B7D8C
07 00 00 00 -> 05 00 00 00
```

This makes the elevation command reachable from the normal boot/right-5 silo without broadly admitting other class-7 commands to right 5.

Optional deliberate rename, approved for 0260 design:

```text
sumtk -> omni
```

The source string is unique and fits in-place:

```text
file offset 0x016E71FF
"sumtk\0" -> "omni\0\0"
```

### 9.2 `sumtk` handler changes

Native handler:

```text
VA 0x00F7DB30
```

Stock behavior rejects rights 4/5/6 before calling `x_cli_passwd(6)`.

Candidate right-5 enable patch:

```text
VA 0x00F7DB54
file offset 0x00F75B54
01 00 00 0A    BEQ reject-right5
 ->
00 00 A0 E1    ARM NOP
```

### 9.3 Safe toggle-back using the same command

Stock handler treats current right 0 as `Same access right`.

Preferred 0260 behavior repurposes only that right-0 case:

```text
if current right == 0:
    set right = 5
    use existing successful-change path
```

Candidate exact edits:

```text
VA 0x00F7DB40 / file 0x00F75B40
LDREQ r0, "Same access right"
 -> MOVEQ r4,#5

VA 0x00F7DB44 / file 0x00F75B44
BEQ same-right-print
 -> BEQ existing-success-store-path @ 0x00F7DB84
```

This yields a single deliberate command with symmetric semantics:

```text
boot(5) --omni+challenge--> FRANK_OMNI(0)
FRANK_OMNI(0) --omni------> boot(5)
```

No separate `omni_off` handler or code cave is required.

## 10. Right-0-only universal ACL patch

The stock generic ACL block is exactly 8 ARM instructions at:

```text
VA 0x00F7ECB8 .. 0x00F7ECD7
file offset 0x00F76CB8
```

Stock semantics:

```text
class >= current_right
reject class 4
reject class 5
reject class 6
```

Preferred 8-instruction replacement:

```asm
cmp  r1,#0
beq  pass          ; only right 0 gets universal access
cmp  r2,r1
blo  reject
cmp  r2,#4
blo  pass          ; preserve 1/2/3 general hierarchy
cmp  r2,#6
bls  reject        ; nonzero generic rights still reject 4/5/6
; class 7 falls through to pass
```

Assembled replacement bytes:

```text
00 00 51 E3  05 00 00 0A
01 00 52 E1  2C 00 00 3A
04 00 52 E3  01 00 00 3A
06 00 52 E3  28 00 00 9A
```

This deliberately changes only right 0:

```text
right 0 -> classes 0,1,2,3,4,5,6,7
```

Rights 1/2/3/4/5/6/7 retain their native class semantics, apart from the single `omni` command intentionally reclassified to class 5.

## 11. Cosmetic right name

The native string `supervisor` is exactly 10 characters, as is `FRANK_OMNI`.

Safe same-size candidate:

```text
file offset 0x016E72F7
"supervisor\0" -> "FRANK_OMNI\0"
```

Then, while OMNI is active:

```text
whoami -> FRANK_OMNI
```

`whoami` itself remains stock class 7 and therefore remains unavailable in normal right 5.

## 12. Security / operational invariants for 0260

0260 must preserve all of these:

```text
normal default remains right 5
OMNI requires explicit `omni` command
OMNI uses native dynamic password index 6
no fixed new FRANK master password embedded
OMNI is RAM-only
same command exits OMNI back to right 5
no fast-init/NAND write
no global vdbg enable
no global d_diag/direct-log enable
kernel reset-proof policy unchanged from accepted 0259
root telnet unchanged
```

The point is deliberate capability, not permanent exposure.

## 13. Required offline build/audit gate — next chat

Before any physical flash, 0260 must be produced reproducibly from the accepted 0259 ZIP and independently audited.

Required checks:

```text
accepted 0259 input hash exact                         PASS
kernel payload byte-identical to accepted 0259        PASS
rootfs semantic diff only /usr/local/bin/bdpprog      PASS
existing 0259 telnet + CLI-TX patches preserved       PASS
usb_print replacement stays inside original footprint PASS
next function at VA 0x00F6652C unchanged              PASS
USB fd>=0 semantics preserved                         PASS
usb_print fd<0 -> SerPrintStr                          PASS
sumtk/omni record preimage exact                       PASS
right-5 reject instruction preimage exact              PASS
right-0 toggle edits exact                             PASS
ACL 8-instruction preimage/replacement exact           PASS
ACL truth-table test all 8x8 combinations              PASS
FRANK_OMNI/sumtk string replacements exact             PASS
password-6 calculator static formula test               PASS
Sony ~cipher helper round-trip tests                   PASS
Sony updater BIN/ID/version/checksums                  PASS
clean-room rebuild byte-for-byte                       PASS
```

No physical test should start until every item passes.

## 14. Proposed physical acceptance sequence — not yet authorized

After a future audited 0260 is explicitly approved for flashing:

```text
1. normal boot: UART remains quiet
2. root telnet remains direct and functional
3. Ctrl+C: date/time line now visible through selective usb_print
4. Password: remains visible
5. login with bp2012somt80 -> normal boot/right5 session
6. verify normal class-5 service work still functions
7. type omni
8. verify UTC challenge + Password are visible
9. generate the encrypted response with the audited host helper
10. enter response -> access-right change success
11. whoami -> FRANK_OMNI
12. use harmless listing/read-only observations to prove cross-silo visibility; do NOT exercise destructive commands
13. type omni again -> return to native boot/right5
14. confirm OMNI-only/class7 command is no longer accepted from right5
15. AC cold boot -> normal right5 behavior, quiet UART, root telnet, persistent CLI all remain PASS
```

A Factory Init regression is not intrinsically required for the OMNI proof because 0260 does not depend on mutable persistent settings and the reset-proof kernel is unchanged. It can be run later only if an explicit regression reason exists.

## 15. AirPlay sequencing after this decision

Gate A v5 is already PHYSICAL PASS / CLOSED. Gate B was technically ready, but is now intentionally paused while 0260 is designed/built/accepted.

Version policy becomes:

```text
M16.R.0259 = accepted reset-proof baseline
M16.R.0260 = selective CLI visibility + deliberate FRANK_OMNI
M16.R.0261 = next expected AirPlay integration package after Gate B/C
```

After 0260 physical acceptance, resume Gate B exactly where it was paused; do not reopen Gate A or the 0259 baseline.
