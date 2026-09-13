# 2026-09-13 — Fast-init UART gate closed; native Sony repair path identified

## Scope

This worklog supersedes the open-ended `fast_init_param` branch at the end of `2026-09-13-uart-global-log-gate-forensics.md`.

No NAND write was performed in this work. The purpose was to reconcile the end of ChatGPT conversation 07 with the repository and finish the offline reverse before any physical repair.

## Physical reference correction

The historical pre-incident NAND work contained two backup attempts. The first attempt was made before the USB mount was actually present and therefore cannot be treated as an authoritative physical NAND backup for every file later found under that path.

The authoritative values for the UART-gate offsets are the bytes explicitly read from the **second, valid, USB-backed pre-incident dump** in the preserved log:

```text
fast_init_param +0x142..+0x145 = 01 01 01 00
fast_init_param +0x3E5..+0x3E8 = 00 FF 00 10
```

Current physical `fast_init_param` readback shows:

```text
+0x142 = 00
+0x143 = 00
+0x144 = 00
```

Do not replace these hardware-state facts with the zeros present in an official update-package image. Package defaults and the pre-incident persistent state of the real Frank are different questions.

## Exact U-Boot -> kernel UART gate

Reverse of the exact official M16.R.0257 U-Boot closes the causal chain.

During normal boot, U-Boot reads the fast-init bytes and constructs the word written to physical address:

```text
0x700080e8
```

For the relevant normal-boot branch:

```text
flags = 0
if fast_init_param[0x143] == 1: flags |= 1
if fast_init_param[0x144] == 1: flags |= 2
write flags -> 0x700080e8
```

The exact official kernel consumes the same word through VA `0xfd0080e8`:

```text
bit 0 = 1 -> disable log
bit 0 = 0 -> enable log

bit 1 = 1 -> disable cli input
bit 1 = 0 -> enable cli input
```

Therefore the physical states are now explained exactly:

```text
PRE-INCIDENT / QUIET
+0x143 = 01
+0x144 = 01
 -> boot word 0x03
 -> disable log
 -> disable CLI input

CURRENT / VERBOSE
+0x143 = 00
+0x144 = 00
 -> boot word 0x00
 -> enable log
 -> enable CLI input
```

This explains all observed symptoms together: Linux/userspace/UI traces on UART, real-time key/UI output, and Ctrl-C reaching Sony's service/password path.

## Closed false branches

The following are no longer candidates for this fault:

```text
IFCON b_s_key_debug       = OFF physically; not cause
aw2s_* callsite NOPs      = symptom suppression only; r4 rejected
upg_status raw delta      = falsified; current == pre-incident byte-for-byte
Power Mode alone          = falsified by verbose captures with Power Mode 0x0
Force-UPG +0x3E3 alone    = not the global UART gate
```

The global UART fault is the persistent fast-init state feeding the U-Boot handoff word.

## DeepSeek historical inversion

The preserved historical work had already observed a physical sequence equivalent to:

```text
bytes 322-325 = 01 01 01 00 -> normal/pattern state
```

Later reasoning compared those persistent hardware bytes against zeros from the update-package image and instructed zeroing the live offsets. That inverted the meaning of the real hardware state.

A factory/default fill such as `FF` also does not restore the quiet state because the U-Boot branch tests `byte == 1`, not merely nonzero.

## Sony-native registry mapping

The exact official `bdpdrv.ko` provides the native `ifcon_rw_registry` mapping:

| Registry | Sony name | fast_init_param offset |
|---:|---|---:|
| `0x1F` / 31 | `DMS_OUTPUT` | `+0x142` |
| `0x20` / 32 | `NMS_OUTPUT` | `+0x143` |
| `0x21` / 33 | `NMS_INPUT` | `+0x144` |
| `0x58` / 88 | `D_USB_CLI_FLAG` | `+0x3E5` |

The exact official `bdpprog` exports:

```text
d_rw_registry @ 0x00795c58
```

and its normal resource-manager path uses `rm_get`/`rm_set`, which reaches the Sony driver registry implementation rather than raw userland `dd` to the MTD partition.

The old invalid-USB-serial branch also proves physically relevant write semantics: it calls `d_rw_registry` with byte value `1` for registries `0x20`, `0x21`, `0x1F`, and `0x58`. We must **not** trigger that branch for repair because it would change two extra registers we do not want to touch.

## Narrow native service CLI found

`bdpprog` contains the service command:

```text
setreg_rw
```

registered as:

```text
Registry Read/Write
access class 5
handler 0x00649d1c
```

The handler proves the syntax:

```text
setreg_rw r <ITEM>
setreg_rw w <ITEM> <VALUE>
```

For the exact two UART-gate bytes, the native names are:

```text
NMS_OUTPUT -> registry 0x20 -> fast_init_param +0x143
NMS_INPUT  -> registry 0x21 -> fast_init_param +0x144
```

Thus the minimal intended repair is conceptually:

```text
setreg_rw w NMS_OUTPUT 1
setreg_rw w NMS_INPUT 1
```

followed by native readback and a true cold boot.

## Serial `Password:` provenance and access class

The `Password:` prompt reached through the currently exposed UART is inside the `bdpprog` CLI implementation itself, not a Linux login prompt.

The exact executable contains the literal service credential:

```text
bp2012somt80
```

which selects access class `5`, exactly matching `setreg_rw`.

That branch also calls:

```text
dm_control_kernel_log(0)
```

which is only a one-byte runtime variable assignment in `bdpprog`; it is not a NAND write. The persistent repair remains solely the two explicit registry writes above.

Other literal service passwords select different access classes and are not substitutes: the parser treats classes 4/5/6 as distinct permission domains rather than a simple numeric hierarchy.

## Current safety gate

**No persistent write has been authorized or executed yet.**

The next physical step must first be read-only:

```text
Ctrl-C on UART
Password: bp2012somt80
setreg_rw r NMS_OUTPUT
setreg_rw r NMS_INPUT
```

Expected current values from the independently dumped partition are both `0`.

Only after that read-only service-CLI path is physically confirmed should the operator authorize the two native writes:

```text
NMS_OUTPUT 0 -> 1
NMS_INPUT  0 -> 1
```

Do not touch `DMS_OUTPUT/+0x142` or `D_USB_CLI_FLAG/+0x3E5` as part of this repair.

## Acceptance

After the two native writes, perform readback, normal shutdown/power removal, and a true cold boot.

PASS requires simultaneously:

```text
fast_init +0x143 = 01
fast_init +0x144 = 01
U-Boot handoff = quiet-state semantics
no "enable log" / "enable cli input" userspace flood
UART returns to the physical COMO ERA behavior
r3 direct-root telnet remains functional
```

If this passes, the clean baseline is accepted and the next project gate is the already-prepared FunctionStatus Gate A v5, followed by native PARTY/AirPlay work.
