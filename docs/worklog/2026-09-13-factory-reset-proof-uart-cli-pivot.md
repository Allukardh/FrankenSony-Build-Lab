# 2026-09-13 — Factory-reset-proof quiet UART + Sony service CLI pivot

## Why this checkpoint exists

The first M16.R.0259 candidate proved the desired runtime architecture but still depended on mutable Sony fast-init state:

```text
NMS_OUTPUT = 1 -> quiet global UART
NMS_INPUT  = 0 -> service CLI RX enabled
bdpprog direct-TX patch -> Password:/Command>/service responses visible
```

The operator correctly required this capability to survive a true Sony Factory Init, not merely normal reboot/cold boot/firmware update.

Therefore the first 0259 ZIP (`SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582`) is now **HOLD / DO NOT FLASH** while a factory-reset-proof 0259 is engineered. It is not a failed runtime design; it is incomplete against the stronger persistence requirement.

## Critical correction about the DeepSeek persistence

DeepSeek's bad behavior survived a factory reset, but the evidence does **not** show that her exact raw-NAND values survived unchanged.

Historical evidence shows:

```text
DeepSeek-era raw values:
  +0x143 = 00
  +0x144 = 00

Factory Init could leave relevant fields at FF.
```

U-Boot tests exact equality to `1`:

```c
if (fast_init[0x143] == 1) flags |= 1;
if (fast_init[0x144] == 1) flags |= 2;
```

Therefore both `00` and `FF` produce the same effective behavior:

```text
bit0 clear -> logging enabled
bit1 clear -> CLI input enabled
```

So the *behavior* persisted through Factory Init even when the stored bytes changed. This is why a one-time raw NAND write of our desired `1/0` pair is not sufficient: Factory Init is a later writer and can overwrite those bytes again.

## Current firmware-persistent pieces

The following are firmware/rootfs changes and therefore are not the part threatened by Factory Init:

```text
persistent direct-root telnet hook
bdpprog CLI TX patch:
  cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2
```

The vulnerable part is only the current dependence on mutable fast-init bits for global log and CLI-input gating.

## Preferred architecture change

Move the FrankenSony normal-UART policy out of mutable fast-init state and into the firmware kernel gate itself.

Exact M16.R.0257 kernel reverse was reproduced from the canonical `kernel_1.bin`:

```text
uncompressed kernel link base: 0xC0008000
boot flags source:             0xFD0080E8
```

Relevant exact code:

```asm
0xC0008730  ldr   r3,[r3,#0xe8]
0xC0008734  ands  r2,r3,#1
             ...
             bit0 set -> g_u4disable_log = 1
             bit0 clear -> g_u4disable_log = 0

0xC0008758  ldr   r3,[r3,#0xe8]
0xC000875C  tst   r3,#2
             ...
             bit1 set -> CLI input = 0
             bit1 clear -> CLI input = 1
```

Candidate factory-reset-proof semantic patch:

```asm
0xC0008734
  e2132001  ands r2,r3,#1
  ->
  e3b02001  movs r2,#1

  Result: always select disable-log path.

0xC000875C
  e3130002  tst r3,#2
  ->
  e3130000  tst r3,#0

  Result: Z is always set, always select enable-CLI-input path.
```

Little-endian instruction bytes:

```text
01 20 13 E2 -> 01 20 B0 E3
02 00 13 E3 -> 00 00 13 E3
```

This would make the project policy independent of `NMS_OUTPUT/NMS_INPUT` values after Factory Init while leaving U-Boot and fast-init storage untouched:

```text
Factory Init may write 00/FF/other values
        |
        v
kernel always:
  global log OFF
  serial CLI input ON
        |
        v
bdpprog 0259 direct-TX patch:
  Password:/Command>/responses visible
```

## Why this is preferred over raw NAND

- a one-time raw NAND write can be overwritten by a future Factory Init;
- no need to fight Sony's configuration lifecycle;
- no raw `/dev/mtdblock24` write;
- no U-Boot modification;
- desired behavior is owned by the custom firmware and survives reset by construction;
- the already-proved native `NMS_OUTPUT=1 / NMS_INPUT=0` physical runtime remains the behavioral reference.

## Required next gate

Before flash:

1. engineer a reproducible kernel-zImage repack with the two exact instruction preimages checked;
2. rebuild the M16.R.0259 package from the trusted M16.R.0258 r3 base;
3. retain the already-proved 4-byte `bdpprog` direct-TX patch and telnet root hook;
4. independently audit uImage CRC/data CRC, MTK BIT/PITIT/XOR, outer Sony BIN/ID/version/XOR and rootfs semantic deltas;
5. only then issue a replacement 0259 package.

Physical acceptance must explicitly include a **true Sony Factory Init** followed by first boot, proving:

```text
quiet UART immediately after reset
Ctrl+C -> visible Password:
password -> visible Command>
service-command output visible
root telnet available
no manual reapplication of NMS_OUTPUT/NMS_INPUT required
```

Only that replacement 0259 can be called the reset-proof baseline.