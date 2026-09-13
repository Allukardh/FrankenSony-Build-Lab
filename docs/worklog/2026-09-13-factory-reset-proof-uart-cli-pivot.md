# 2026-09-13 — Factory-reset-proof quiet UART + Sony service CLI pivot

## Why this checkpoint exists

The first M16.R.0259 candidate proved the desired runtime architecture but still depended on mutable Sony fast-init state:

```text
NMS_OUTPUT = 1 -> quiet global UART
NMS_INPUT  = 0 -> service CLI RX enabled
bdpprog direct-TX patch -> Password:/Command>/service responses visible
```

The operator correctly required this capability to survive a true Sony Factory Init, not merely normal reboot/cold boot/firmware update.

Therefore the first 0259 ZIP (`SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582`) is **SUPERSEDED / DO NOT FLASH**. It was not a failed runtime design; it was incomplete against the stronger persistence requirement.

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

## Firmware-persistent pieces already proved

The following are firmware/rootfs changes and are not threatened by Factory Init:

```text
persistent direct-root telnet hook
bdpprog CLI TX patch:
  cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2
```

The vulnerable part in the first candidate was only the dependence on mutable fast-init bits for global log and CLI-input gating.

## Reset-proof architecture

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

Production semantic patch:

```asm
0xC0008734
  e2132001  ands r2,r3,#1
  ->
  e3b02001  movs r2,#1

  Result: always select/store the existing disable-log path.

0xC000875C
  e3130002  tst r3,#2
  ->
  e3130000  tst r3,#0

  Result: Z always set, always select/store the existing enable-CLI-input path.
```

Little-endian instruction bytes:

```text
01 20 13 E2 -> 01 20 B0 E3
02 00 13 E3 -> 00 00 13 E3
```

This makes the project policy independent of `NMS_OUTPUT/NMS_INPUT` values after Factory Init while leaving U-Boot and fast-init storage untouched:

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

The behavior forced by these two kernel instructions is not new/unproved behavior: the real Frank already physically passed the equivalent state produced by native `NMS_OUTPUT=1 / NMS_INPUT=0`.

## Why this is preferred over raw NAND

- a one-time raw NAND write can be overwritten by a future Factory Init;
- no need to fight Sony's configuration lifecycle;
- no raw `/dev/mtdblock24` write;
- no U-Boot modification;
- desired behavior is owned by the custom firmware and survives reset by construction;
- the physically proved `NMS_OUTPUT=1 / NMS_INPUT=0` runtime is the behavioral reference.

## Kernel repack method — closed offline

The kernel BIT payload is ID 14 and is a legacy uImage containing an ARM zImage.

Canonical base kernel payload:

```text
BIT id     14
4.bin off  0x0006DE10
uImage size 2,273,764 bytes
SHA256 b059b3abf1a869552e3a66ec892395a9d4dbe971d57aab067503eef856b95b59
```

The zImage gzip member begins at uImage-data offset:

```text
0x43D5
```

Original gzip member length:

```text
2,256,275 bytes
```

After changing only the two decompressed ARM instructions and recompressing at gzip level 9 while preserving the exact original 10-byte gzip header:

```text
new gzip member length 2,255,103
slack                  1,172 bytes
```

The new member is shorter, so the build pads those 1,172 bytes with zeros up to the **original fixed `piggy_data_end`/input window**. This preserves the zImage linker tail at its exact original address. The 60-byte linker tail is verified byte-for-byte unchanged.

The uImage payload size/load/entry stay unchanged; only HCRC/DCRC are recomputed:

```text
reset-proof kernel uImage SHA256
1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb

HCRC 0xC85FE886
DCRC 0xAA07391E
```

Independent decompression of the rebuilt kernel proves its uncompressed delta is confined to the two intended instruction locations. Because several bytes are identical between pre/post encodings, the actual changed byte offsets are:

```text
+0x736
+0x737
+0x75C
```

No other decompressed kernel byte changes.

## Final M16.R.0259 reset-proof build — OFFLINE PASS

The package was rebuilt directly from the canonical physically accepted M16.R.0258 r3 base:

```text
base ZIP SHA256
54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
```

Rootfs remains the already-audited CLI-TX rootfs:

```text
size   77,791,232
SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

`bdpprog` remains:

```text
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5    362dd6cac3be66fbc9d06616576a7846
```

Final reset-proof `4.bin`:

```text
size   80,972,848
SHA256 50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
inner XOR-u32 0xEA71A1B1
```

PIT/BIT metadata/offsets/sizes are byte-equivalent to r3. Exactly two BIT payload IDs change:

```text
14 = kernel
17 = rootfs
```

All other BIT payloads are identical.

Final updater members:

```text
359799e243a9abff82a1e9f9d0327564be27ac58c8630b9119e2775729732241  UPDATE/MSB16-FW.BIN     82,810,144
e60b40505f8614a76f61bddd7c763f776178dd9facf1c018882c6d4475912e12  UPDATE/MSB16-FW.ID             160
d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce  UPDATE/MSB16-FW_MB.BIN  26,424,128
9962d5beb595c92a9b76ba722e6e4a552eea027646b2841154f370f83e947053  UPDATE/MSB16-FW_MB.ID          160
```

Checksums:

```text
main XOR-u64 0x027A40B7DA58DD19
MB   XOR-u64 0xFBE68D5997AE2DB5
```

Canonical delivery ZIP **replaces the earlier candidate under the same delivery filename**:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

A second clean-room rerun reproduced this ZIP byte-for-byte.

## Independent offline audit — PASS

The independent audit verifies:

```text
canonical r3 input identity                       PASS
final ZIP identity/order                         PASS
main BIN/ID version/size/XOR                     PASS
MB BIN/ID version/size/XOR                       PASS
4.bin fixed size                                 PASS
PIT/BIT metadata byte-equivalent                 PASS
only BIT payload IDs 14 and 17 changed           PASS
4.bin inner XoRS/SRoX + XOR-u32                  PASS
rootfs semantic diff only bdpprog                PASS
bdpprog direct-TX ARM instruction                PASS
kernel uImage size/load/entry                    PASS
kernel HCRC/DCRC                                 PASS
kernel gzip decompression                        PASS
new gzip fits original fixed input window        PASS
zImage linker tail byte-for-byte                 PASS
decompressed kernel delta only intended opcodes  PASS
clean-room rebuild byte-for-byte                 PASS
```

Classification:

```text
M16.R.0259 reset-proof build/audit = OFFLINE PASS
normal physical flash/boot acceptance = PENDING
Factory Init acceptance = PENDING
```

## Physical acceptance gate

After the normal Sony update:

```text
1. normal boot: no global flood
2. TCP/23 -> direct root #
3. running bdpprog MD5 = 362dd6cac3be66fbc9d06616576a7846
4. Ctrl+C -> visible Password:
5. bp2012somt80 -> visible Command>
6. service command output visible
7. menu/source/volume activity -> no global flood
8. true AC cold boot -> repeat
```

Then the decisive reset-proof gate:

```text
9. perform true Sony Factory Init
10. allow reset/reboot to complete
11. restore network connectivity only if the Sony reset cleared it
12. DO NOT write NMS_OUTPUT or NMS_INPUT
13. UART must remain quiet in normal use
14. telnet root must work once network is available
15. Ctrl+C -> visible Password:
16. bp2012somt80 -> visible Command>
17. read NMS_OUTPUT/NMS_INPUT only to record what Factory Init actually left
18. menu/source/volume -> still no flood
19. final AC cold boot -> repeat all three access/quietness checks
```

Final production acceptance requires simultaneously, after Factory Init + AC boot:

```text
TELNET ROOT
+
CTRL+C / PASSWORD / COMMAND>
+
NO GLOBAL UART FLOOD
```

If any step fails, preserve the complete UART capture and do not repair fast-init before analysis.

## Canonical supersession

The earlier 0259 candidate:

```text
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

is permanently superseded and must not be flashed.

The current candidate is only:

```text
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Only after the physical normal/cold/factory-reset gate passes can M16.R.0259 be called the accepted reset-proof production baseline.