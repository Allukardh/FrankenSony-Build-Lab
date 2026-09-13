# 2026-09-13 — Serial UI-trace correction; r4 rejected

## Decision

**M16.R.0258 r4 is REJECTED and must never be flashed.**

**M16.R.0258 r3 is restored as the clean baseline and is accepted:** offline build/audit PASS + physical direct-root telnet PASS.

The former requirement to eliminate the serial `aw2s_input_key` / `aw2s_input_kongge` output before accepting the baseline was based on a historical misclassification.

## Runtime fact that falsified IFCON key-debug

On the physically installed clean r3, a read-only probe of the exact official `bdpdrv.ko` runtime global showed:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Therefore the observed serial output was present while the true `b_s_key_debug` was OFF. Do not use `keycheck_on`, `keycheck_fn`, guessed fast-init bytes, or a `bdpdrv.ko` patch to address these lines.

## Original Cherry/DeepSeek chronology recovered from SQLite

The preserved Cherry Studio SQLite snapshot and original attached serial capture close the historical sequence.

### 1. DeepSeek proposed Force UPG

The first proposed one-byte operation was:

```sh
printf '\x01' | dd of=/dev/mtdblock24 bs=1 seek=995 conv=notrunc
```

Target:

```text
fast_init_param + 0x3E3 = Force UPG one-shot
```

### 2. First attached serial capture

Original attachment/file entry:

```text
01a055d3-85c7-7125-ba12-0ef4e0d7f760.txt
original Cherry label: passo 1.txt
```

The same capture contains all of the following:

```text
normal boot mode!
...
Not Force UPG mode!
...
enable log
...
aw2s_input_key= ...
aw2s_input_kongge= ...
```

Thus the captured boot was not in Force-UPG mode, while the UI trace was already visible.

The serial file contains 15 occurrences of `aw2s_input_key=` and 15 of `aw2s_input_kongge=` in the captured UI-startup sequence, surrounded by normal playback/UI initialization.

### 3. User recognized the real-time/UI nature immediately

In the next Cherry message, before the later full-partition write had completed, the user reported that the terminal kept generating data and that generation occurred when interacting with the Frank — "parece ações em tempo real".

DeepSeek replied that these were real-time `bdpprog` debug prints and evidence the application was alive.

### 4. Dangerous full-partition write came later

Only after DeepSeek decided the one-byte Force-UPG write had not stuck did it prescribe:

```sh
dd if=/dev/mtdblock24 of=/mnt/sda1/fip.bin bs=4096
printf '\x01' | dd of=/mnt/sda1/fip.bin bs=1 seek=995 conv=notrunc
dd if=/mnt/sda1/fip.bin of=/dev/mtdblock24 bs=131072
```

That operation hung while the live system was using NAND and led to a forced power cycle. This is a separate event from the already-observed UI trace. Direct live `bs=131072` `/dev/mtdblock24` writes remain permanently prohibited.

### 5. Historical causal mistake

After the forced reboot, the user described the unit as having booted "normal em debug" and noted that Ctrl-C on serial produced a `Password:` prompt.

DeepSeek then asserted that the partial `dd` had set a flag that enabled "modo debug". That assertion was not proved and contradicts the earlier chronology: the real-time serial/UI trace was already present in the prior `Not Force UPG mode!` capture, and that earlier boot itself printed `enable log`.

The password prompt is also not proof that IFCON key-debug was enabled; the platform has a native service/CLI path on serial.

## What the `aw2s_*` lines actually are

Static reverse of exact M16.R.0257-derived `bdpprog` maps:

```text
aw2s_input_key= %d
aw2s_input_kongge= %d
```

to Sony UI code in `pb_normal_view_key_ui()` through `c_dbg_stmt()` calls.

This explains the original observation that serial output changes as the user operates the Frank: the console exposes runtime UI/application diagnostics.

These sites are part of the original Sony executable. Their existence is not evidence of an injected DeepSeek firmware patch.

## Why reflashing official firmware did not "fix" it

The specific UI trace callsites exist in the official Sony `bdpprog`; a clean official-derived rootfs therefore retains them. Reflashing original firmware is not expected to remove original diagnostic code.

Separate persistent/hardware service-state experiments (Force UPG, fast-init registers, diag-pin/GPIO work) must not be conflated with these UI trace strings.

## r4 postmortem

A temporary r4 was built as r3 plus two NOPs at the `c_dbg_stmt()` callsites:

```text
file 0x005B3B40: 44 F8 26 EB -> 00 00 A0 E1
file 0x005B3B7C: 35 F8 26 EB -> 00 00 A0 E1
```

The package-level audit was technically correct: r3->r4 changed only those eight executable bytes. But the product premise was wrong. The patch would suppress original Sony UI diagnostics rather than restore a proven altered state.

Therefore:

```text
r4 = REJECTED / NEVER FLASH
r3 = CLEAN BASELINE / ACCEPTED
```

## Originality policy

For the clean baseline, preserve Sony logging/diagnostic behavior. Do not NOP original trace callsites merely for console aesthetics.

If cleaner serial capture is desired, filter known noisy lines on the host/capture side rather than modifying Frank firmware.

Native debug/service mechanisms remain available for future diagnostics because r3 does not remove them.

## Next gate

Clean-baseline cleanup is closed. Resume the product path:

```text
Gate A v5
 -> FunctionStatus validation on clean r3
 -> Gate B / native PARTY service path
 -> AirPlay integration on user-selected AUDIO
```
