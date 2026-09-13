# 2026-09-13 — Original UART behavior and global log/CLI gate forensics

## User correction that reopens the baseline gate

The user supplied the physical reference capture `BDV-E2100_boot_115200(COMO ERA).txt` and clarified the key requirement:

> Before the DeepSeek/Cherry incident, operating Frank did not cause the UART terminal to continuously mirror Linux/bdpprog/UI activity. The normal serial behavior was low-level boot output followed by silence. The project must restore that original behavior, not merely suppress selected strings.

This corrects the previous interpretation that the `aw2s_*` output was harmless baseline noise.

## Original vs altered physical behavior

### Original physical capture

`BDV-E2100_boot_115200(COMO ERA).txt` contains two boot attempts. The relevant sequence is:

```text
Power Mode = 0x0
upg pin=1, diag pin=1
normal boot mode!
...
write dram: SBDV
```

The capture then ends without the Linux/userspace flood.

No occurrences were found of:

```text
enable log
enable cli input
aw2s_input_key
aw2s_input_kongge
<PLAYBACK>
<ACFG>
```

### First preserved altered capture

`01a055d3-85c7-7125-ba12-0ef4e0d7f760.txt` contains:

```text
normal boot mode!
Not Force UPG mode!
...
enable log
enable cli input
...
kernel/module startup
...
aw2s_input_key= ...
aw2s_input_kongge= ...
<PLAYBACK> ...
<ACFG> ...
```

The user had correctly observed in the original Cherry conversation that the serial output occurred in real time while operating Frank.

## What the `aw2s_*` strings mean

Static reverse still maps:

```text
aw2s_input_key= %d
aw2s_input_kongge= %d
```

to original Sony UI trace sites in `pb_normal_view_key_ui()`.

That does **not** imply their continuous exposure on UART is the original product state. The callsites are leaves; the actual fault is the global path allowing application diagnostics onto the UART.

Therefore the temporary r4 NOP patch remains rejected.

## IFCON `b_s_key_debug` is not the cause

Physical read-only probe on installed r3:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

The true IFCON key-debug flag is OFF while the verbose UART state is present.

## Kernel global UART gate

Static reverse of the exact official M16.R.0257 kernel shows a 32-bit boot word read from:

```text
kernel VA 0xfd0080e8
```

At least two low bits have direct semantics:

```text
bit 0 = 1 -> disable log
bit 0 = 0 -> enable log

bit 1 = 1 -> disable cli input
bit 1 = 0 -> enable cli input
```

This matches the altered physical output, which explicitly prints:

```text
enable log
enable cli input
```

The corresponding bootloader physical register is:

```text
0x700080e8
```

Thus the current research target is the bootloader/preloader source that populates this word, not the `bdpprog` UI callsites.

## `Power Mode` eliminated as sole cause

The first altered capture has `Power Mode = 0xff`, while the original has `Power Mode = 0x0`. However, later verbose captures exist with `Power Mode = 0x0` and still show `enable log` / `enable cli input`.

Therefore `Power Mode` alone is not the UART gate.

## Official U-Boot `dis_log`

The official U-Boot contains command `dis_log` with help `log_enable` and options:

```text
on
off
app
driver
mmw
mw
sys
```

Its handler edits a field at `upg_status + 0xA0` and persists the structure through `_i_set_upg_status_into_nand` to the NAND partition named `upg_status`.

Observed handler semantics include:

```text
dis_log on  -> OR low byte with 0xFF -> "set print disable success"
dis_log off -> clear low byte        -> "set print enable success"
```

This proves Sony/MediaTek provided a persistent print-control mechanism outside the rootfs.

However, the physical comparison below now proves that the current abnormal UART state is **not** caused by a persistent difference in the raw `upg_status` partition.

## Pre-incident NAND backup

Drive folder:

```text
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY
```

contains raw `upg_status.bin`, captured before the DeepSeek Force-UPG incident.

Identity:

```text
size   1,048,576
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
```

The first valid `upg_status` structure is 0xAC bytes. The dword at `+0xA0` in this pre-incident, physically quiet state is:

```text
0x00000000
```

## 2026-09-13 physical current `upg_status` comparison — EXACT MATCH

The user read `/dev/mtdblock22` (`upg_status`) read-only to USB:

```text
size   1,048,576
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
```

Byte-for-byte comparison against the preserved pre-incident `upg_status.bin`:

```text
changed bytes = 0
files identical = YES
```

Therefore:

```text
raw upg_status persistent delta = FALSIFIED
```

The `dis_log` persistent store is not the current cause. Do not write `upg_status` and do not use `dis_log` as a blind repair.

## Pre-incident `fast_init_param` reference prepared

The same preserved NAND backup contains:

```text
fast_init_param.bin
size   2,097,152
MD5    34c16c88f773ff911783aa0bb8e72c0f
SHA256 e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e
```

Selected pre-incident bytes, recorded only as comparison anchors without assigning new semantics:

```text
+0x142 = 0x01
+0x143 = 0x01
+0x144 = 0x01
+0x149 = 0x00
+0x3E3 = 0xFF
+0x3E5 = 0x00
```

These values supersede earlier secondary-document recollections where some of the same offsets were described differently. The raw pre-incident NAND backup is authoritative for this comparison.

## Historical DeepSeek sequence

A complete NAND backup was made before the incident.

DeepSeek then instructed:

```sh
printf '\x01' | dd of=/dev/mtdblock24 bs=1 seek=995 conv=notrunc
```

where `+0x3E3` was treated in the historical work as the Force-UPG one-shot.

The first preserved verbose capture followed this experiment. It reported `Not Force UPG mode!`, yet exposed the global Linux/userspace logging state.

DeepSeek later instructed an unsafe full-partition live rewrite of `mtd24` with `bs=131072`; it hung and required power removal. That operation is permanently prohibited.

Later attempts to alter Force-UPG and related fast-init bytes did not restore the original quiet UART state.

A search of the exact Cherry SQLite found no explicit `dis_log` command issued by DeepSeek.

## Current gate

No write is authorized.

The `upg_status` branch is now closed. Next discriminant:

```text
read current /dev/mtdblock24 (fast_init_param) to USB
 -> hash
 -> compare byte-for-byte against pre-incident fast_init_param.bin
 -> inspect every actual delta, not only historical guessed offsets
```

Decision:

```text
current fast_init_param differs
 -> reverse only the real deltas through preloader/U-Boot semantics

current fast_init_param identical
 -> persistence is elsewhere; continue tracing preloader/hardware/service state -> 0x700080e8
```

Acceptance target:

```text
r3 telnet remains direct-root PASS
+
cold boot UART returns to the physical "COMO ERA" behavior
=
final clean baseline accepted
```

Only then resume Gate A v5 / native PARTY AirPlay work.
