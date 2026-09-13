# 2026-09-13 — Quiet UART + persistent Sony service CLI: physical PASS and M16.R.0259 design

## Executive result

The FrankenSony UART problem and the desired service-access state are now separated cleanly and physically proved.

The device can run with:

```text
NMS_OUTPUT = 1  -> global/kernel/userspace UART flood suppressed
NMS_INPUT  = 0  -> Sony/bdpprog service CLI RX remains enabled
DMS_OUTPUT = 0  -> left untouched; not required by normal-boot gate
```

and, independently, route the service CLI's own TX through Sony's direct UART path:

```text
cli_boot_print_str()
  -> SerPrintStr()
  -> /dev/drv_uart2
```

Physical runtime result on the real Frank:

```text
true cold boot                    PASS
original-like quiet UART          PASS
remote/menu operation flood       ABSENT
persistent direct-root telnet     PASS
Ctrl+C received by service CLI    PASS
bp2012somt80 password accepted    PASS
Command> usable                   PASS
setreg_rw output visible          PASS
quiet menu operation while CLI TX PASS
```

This is the first physically proved state that simultaneously preserves quiet normal operation, root telnet and usable Sony `Command>` access.

## 1. Starting physical state

Canonical clean firmware installed before this work:

```text
M16.R.0258 r3
Sony M16.R.0257-derived runtime
persistent direct-root telnet TCP/23
```

After the authorized Sony-native registry write:

```text
setreg_rw w NMS_OUTPUT 1
```

with readback:

```text
DMS_OUTPUT = 0
NMS_OUTPUT = 1
NMS_INPUT  = 0
```

a real AC cold boot returned the UART to the historical shape:

```text
preloader / DRAM / ARM2 / early U-Boot
normal boot mode!
reads fast_init +0x142/+0x143/+0x144
write dram: SBDV
UART quiet thereafter
```

Normal remote/menu operation no longer produced the former `bdpprog`, playback, ACFG, UI and `aw2s_*` flood.

Telnet root remained fully functional.

## 2. Correction of the first Ctrl+C interpretation

Initially `Ctrl+C` appeared to do nothing after `NMS_OUTPUT=1`, and a blind `fldall_on` test also failed. That was provisionally interpreted as the service CLI becoming unavailable.

This interpretation was later disproved.

Reverse of the exact official M16.R.0257 `bdpprog` identified the relevant userspace state:

```text
e_cli_enabled       @ 0x01B86FAC
_fgUserEnableInput  @ 0x01B86FB8
cli polling print   @ 0x019E2F04
```

State machine:

```text
cli_init:
  e_cli_enabled = 2

state 2 + Ctrl+C (0x03):
  e_cli_enabled = 1

correct password:
  e_cli_enabled = 0
```

`_fgUserEnableInput != 0` is required for the CLI input thread to consume characters.

Therefore the correct question was not whether a visible `Password:` appeared, but whether `Ctrl+C` changed the internal state while TX was globally suppressed.

## 3. Read-only physical RAM probe

A static ARM/EABI read-only ptrace helper was used:

```text
frank_cli_probe
size    3260
SHA256  6e73edb9b78b523078d4fd22b0ff6fd072a5c0bbcdc43fe4b31453de91bdb412
MD5     3073cfa6cea65586632ce91ff3f10734
```

The helper performs only:

```text
PTRACE_ATTACH
wait
PTRACE_PEEKDATA
PTRACE_DETACH
```

No POKE, NAND, fast-init or firmware write.

Physical process:

```text
bdpprog PID = 756
```

After the earlier Ctrl+C, while the UART still appeared silent:

```text
addr=0x01b86fac
word=0x00000001
byte=0x00000001

addr=0x01b86fb8
word=0x00000001
byte=0x00000001

addr=0x019e2f04
word=0x00000000
byte=0x00000000
```

Interpretation:

```text
e_cli_enabled       = 1 -> Ctrl+C WAS received; waiting for password
_fgUserEnableInput  = 1 -> CLI RX is alive
polling_print       = 0 -> CLI still uses the normal/suppressed TX route
```

The password `bp2012somt80` was then entered without sending another Ctrl+C.

Read-only probe immediately afterward:

```text
e_cli_enabled       = 0
_fgUserEnableInput  = 1
polling_print       = 0
```

Classification:

```text
Ctrl+C RX                 PHYSICAL PASS
password validation       PHYSICAL PASS
CLI authenticated in RAM  PHYSICAL PASS
TX visibility             still suppressed at this point
```

The previous blind `fldall_on` negative result is not evidence that RX was dead; the second Ctrl+C used during that blind sequence occurred after the first Ctrl+C had already moved the state machine into password handling and contaminated the blind interaction.

## 4. Why `log_stop` made Command> visible but leaked limited diagnostics

The built-in Sony command:

```text
log_stop
```

was then executed after successful authentication.

Physical result:

```text
<Booting> LOG not output
Command>
```

The terminal became usable again, but a much smaller set of messages appeared, principally:

```text
<_ifcon_lirc_det_timeout>: Time out
<IFCON_CEC> Receive from buffer...
```

The old global avalanche did NOT return.

Static reverse explains this exactly. `log_stop` couples two independent mechanisms:

```text
1. d_diag_set_log_stop(1)
   -> HAL_SET_DRV_DIS_PRINT(1)
   -> diagnostic direct-print routing

2. cli_boot_set_polling_print(1)
   -> CLI polling/direct TX enabled
```

The CLI direct-print flag is:

```text
0x019E2F04
```

and controls `cli_boot_print_str()`:

```text
polling = 0 -> normal/common CLI TX path
polling = 1 -> SerPrintStr() -> /dev/drv_uart2
```

A separate diagnostic-direct flag exists at:

```text
0x0190D328
```

and controls diagnostic printing independently. This explains why `log_stop` restored `Command>` but also exposed `lirc`/CEC diagnostic lines through the direct channel.

Evidence capture:

```text
saida(20260913-194746)
```

contains the visible `Command>` plus the limited `lirc`/CEC messages, not the former global userspace/kernel flood.

## 5. Separation test: direct CLI TX only

`log_stop_fn` was executed first.

Physical result:

```text
terminal becomes silent again
```

Then a one-byte RAM-only helper enabled only the CLI polling/direct-TX flag while leaving the diagnostic-direct flag alone:

```text
frank_cli_poll
size    2476
SHA256  3dc31a4142efce4cf3ba7fb221de78f4f26bc024fcfda7528928fa47a608e057
MD5     ba37f1109a7b7481088a21b607e53135
```

Its intended write is only:

```text
bdpprog 0x019E2F04 <- 1
```

No persistent storage is touched.

### Diagnostic-output bug in the helper

The helper's own printed readback showed:

```text
cli_poll_before=0xfffffff2
diag_direct_before=0xfffffff2
cli_poll_after=0xfffffff2
```

This is NOT the Frank state. The helper used the raw ARM ptrace syscall incorrectly for `PTRACE_PEEKDATA`: on this ABI the read word is returned through the `data` pointer, but the helper supplied a null data pointer for its diagnostic PEEK calls. `0xfffffff2` is the resulting `-EFAULT` path.

The POKEDATA call is separate and physically succeeded. This helper must not be reused as a trustworthy reader; `frank_cli_probe` is the accepted read-only reader.

The behavioral result independently proves the intended RAM write:

1. immediately after the helper, a single Enter on UART restored `Command>`;
2. `setreg_rw r NMS_OUTPUT` produced visible command output;
3. extensive navigation/operation of the Frank produced no former flood and no recurring menu/action traces.

Operator classification:

```text
CLI direct TX only            PHYSICAL PASS
Command> visible              PHYSICAL PASS
setreg_rw response visible    PHYSICAL PASS
normal UI/menu flood absent   PHYSICAL PASS
```

This is the key experiment that separates the desired CLI TX from the unwanted global/diagnostic UART output.

## 6. Final architecture

The proved target architecture is:

```text
Persistent Sony fast-init:
  NMS_OUTPUT = 1
      -> kernel/global normal logging disabled

  NMS_INPUT = 0
      -> serial CLI input accepted

bdpprog CLI TX:
  always use SerPrintStr()
      -> /dev/drv_uart2

Diagnostic direct-print mode:
  remain OFF
```

Result:

```text
normal boot / menu activity -> quiet
Ctrl+C                      -> service CLI state transition
Password:                   -> visible through direct CLI TX
Command>                    -> visible through direct CLI TX
service command responses   -> visible
Linux root telnet           -> independently available
```

## 7. Minimal persistent firmware patch

Exact function in the canonical r3 `bdpprog`:

```text
cli_boot_print_str @ VA 0x00F668F8
```

Relevant instructions in r3:

```asm
0x00F66904  ldrb r3,[...cli_polling...]
0x00F66908  cmp  r3,#0
0x00F6690C  beq  0x00F66918      ; common TX when polling == 0
0x00F66910  pop  {r4,r5,r6,lr}
0x00F66914  b    SerPrintStr
```

Canonical r3 file offset:

```text
0x00F5E90C
```

Preimage:

```text
01 00 00 0A    ; ARM BEQ
```

Production patch:

```text
00 00 A0 E1    ; ARM NOP / mov r0,r0
```

Resulting flow always falls through to `SerPrintStr()` for `cli_boot_print_str()`, without setting the diagnostic-direct flag and without re-enabling global logging.

This is one 4-byte instruction replacement; because the second byte is `00` in both encodings, exactly three byte values differ between r3 and the 0259 `bdpprog`.

Important exclusions:

```text
NO NOP of aw2s_* prints
NO d_diag_printf global redirection
NO permanent log_stop
NO bdpdrv.ko patch
NO raw MTD write
NO DMS_OUTPUT change
NO FORCE_UPG change
NO D_DIAG_MODE change
NO D_USB_CLI_FLAG change
```

## 8. Persistent registry contract for the project baseline

Current physically proved project-enhanced state:

```text
DMS_OUTPUT = 0   intentionally left untouched; not needed in normal boot
NMS_OUTPUT = 1   required for quiet global UART
NMS_INPUT  = 0   required for serial service-CLI RX
```

Other currently known persistent values are not part of this solution and remain untouched:

```text
D_DIAG_MODE
FORCE_UPG
D_USB_CLI_FLAG
other fast-init configuration fields
```

The historical original Sony state was `01/01/01` for DMS_OUTPUT/NMS_OUTPUT/NMS_INPUT. The FrankenSony engineering baseline deliberately keeps `NMS_INPUT=0` instead of restoring original `1`, because this preserves the service CLI while `NMS_OUTPUT=1` restores quiet output behavior.

### Factory-reset caveat

A Sony Factory Init/reset is known to be able to leave these fast-init fields at `FF`. U-Boot tests equality to `1`, so `FF` behaves like `0` for the normal log/input gate.

Therefore the M16.R.0259 package must NOT be described as self-healing these persistent Sony registers. It intentionally performs no automatic NAND/config write.

After any true Factory Init, the accepted project registry contract must be revalidated and, if needed, restored through the native Sony CLI only:

```text
setreg_rw w NMS_OUTPUT 1
setreg_rw w NMS_INPUT 0
```

with immediate readback and cold boot.

Normal firmware update/power-cycle is a different operation and does not itself imply a Factory Init.

## 9. M16.R.0259 build policy

M16.R.0258 r3 is the trusted physically accepted base for the next package.

M16.R.0259 scope is intentionally only:

```text
M16.R.0258 r3 functionality
  = clean M16.R.0257-derived runtime
  + persistent direct-root telnet

PLUS
  + one 4-byte ARM instruction patch in bdpprog
    forcing service-CLI boot printing to Sony SerPrintStr/direct UART path

NO AirPlay product integration yet
```

AirPlay is reserved for the next meaningful product version after 0259 physical acceptance, expected to be M16.R.0260 if no intermediate baseline fix is required.

## 10. Offline M16.R.0259 candidate build — PASS

Built from the canonical physical-pass r3 package:

```text
base ZIP
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
size   107,023,773
```

The r3 SquashFS was round-tripped through the same `squashfs-tools-ng 1.0.0` tar route used by the project. A control rebuild is semantically identical to r3. The production 0259 SquashFS differs semantically from r3 in exactly one object:

```text
regular file /usr/local/bin/bdpprog differs
```

No other rootfs semantic delta exists.

### 0259 `bdpprog`

```text
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5    362dd6cac3be66fbc9d06616576a7846
```

r3 -> 0259 differing byte values:

```text
0x00F5E90C  01 -> 00
0x00F5E90E  00 -> A0
0x00F5E90F  0A -> E1
```

The complete 4-byte instruction is `01 00 00 0A -> 00 00 A0 E1`.

### Preserved root mechanisms

`/bin/franktel` remains exact:

```sh
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

```text
franktel SHA256 a1215a45a32618c3adfb3806d1e5f7160bcf40453f908ab215b0a3247b89e754
bdpdrv.ko SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

### 0259 rootfs / MTK object

```text
rootfs size   77,791,232
rootfs SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08

4.bin size    80,972,848
4.bin SHA256  db9ccdae3c0678a6e2f9ed0468b286bcc1e23de5f7b43754abd7874d681ba343
inner XOR-u32 0x5E38D891
rootfs id     17
rootfs offset 0x002C9950
```

Rootfs size and MTK object size remain unchanged from r3.

### Sony updater members

```text
cc3295944f9b32828c652ed6fcddc0fced12bf27612a0ac5eaab890831d07526  UPDATE/MSB16-FW.BIN     82,810,144
7290c4e3703f08eb564feb763ee0ca363827f75469f699a87ceb3c1f86e85bf5  UPDATE/MSB16-FW.ID             160
d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce  UPDATE/MSB16-FW_MB.BIN  26,424,128
9962d5beb595c92a9b76ba722e6e4a552eea027646b2841154f370f83e947053  UPDATE/MSB16-FW_MB.ID          160
```

Stored/recomputed updater checksums:

```text
main XOR-u64 0xD4D3CE715116BADA
MB   XOR-u64 0xFBE68D5997AE2DB5
```

Final candidate ZIP:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,057
SHA256  804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
MD5     b99a06a89e06d20dbec7832c1c2f87cc
```

Independent offline audit passed:

```text
main BIN/ID version/size/XOR      PASS
MB BIN/ID version/size/XOR        PASS
embedded 4.bin identity           PASS
inner XoRS/SRoX + XOR-u32         PASS
rootfs id17/offset/identity       PASS
final bdpprog identity            PASS
bdpdrv.ko official identity       PASS
franktel identity                 PASS
CLI direct-TX ARM patch           PASS
SquashFS semantic diff only bdp   PASS
```

## 11. Physical acceptance gate for M16.R.0259

The 0259 build is **OFFLINE PASS / PHYSICAL PENDING** until installed on Frank.

Do not call it the final accepted production baseline until the real-device gate passes.

After normal Sony update installation:

```text
1. boot normally with UART capture from first byte
2. verify no global Linux/userspace/menu flood
3. verify TCP/23 opens directly to root #
4. verify running bdpprog MD5 = 362dd6cac3be66fbc9d06616576a7846
5. after settled boot, Ctrl+C once
6. Password: must be visible
7. enter bp2012somt80
8. Command> must be visible
9. run: setreg_rw r NMS_OUTPUT
10. verify command output is visible
11. operate menus/functions/volume and confirm no former flood
12. perform true AC cold boot and repeat root + CLI + quietness checks
```

If a Factory Init is deliberately performed before/after installation, first read back `NMS_OUTPUT` and `NMS_INPUT`; reapply the project contract through native `setreg_rw` if Factory Init changed them.

## 12. Supersession

This worklog supersedes the service-CLI limitation conclusion in:

```text
docs/worklog/2026-09-13-quiet-uart-baseline-acceptance.md
```

That earlier worklog remains valid for the cold-boot quiet-UART and telnet physical PASS, but its conclusion that the service CLI was unavailable with `NMS_OUTPUT=1` is false. The CLI RX remained alive; its normal TX path was suppressed.

The new canonical conclusion is:

```text
NMS_OUTPUT=1 + NMS_INPUT=0
  -> quiet global UART + live CLI RX

CLI direct TX via SerPrintStr
  -> usable visible Sony service CLI without restoring the flood
```
