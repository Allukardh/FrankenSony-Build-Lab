# M16.R.0259 — reset-proof quiet UART + persistent Sony service CLI

This directory reproduces the **physically accepted M16.R.0259 production baseline**. It supersedes the earlier CLI-TX-only 0259 candidate (`SHA256 804886a0...`), which must not be flashed.

Canonical records:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
docs/worklog/2026-09-13-factory-reset-proof-uart-cli-pivot.md
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
```

## Product result

M16.R.0259 is based on the physically accepted M16.R.0258 r3 package and makes the three Frank service-access properties independent of Sony Factory Init persistent values:

```text
1. direct-root telnet TCP/23 remains persistent
2. global/kernel/userspace UART flood remains disabled
3. Sony service CLI remains reachable by Ctrl+C/password and has visible dedicated TX
```

This is not only an offline design. The final package was installed on the real Frank and physically passed:

```text
normal update/boot                   PASS
true AC cold boot                    PASS
true Sony Factory Init               PASS
post-reset final AC cold boot        PASS
direct-root telnet                   PASS
Ctrl+C/password/Command>             PASS
service-command output               PASS
former global UART flood             ABSENT
manual NMS repair after reset        NOT REQUIRED
```

## Persistent firmware patches

### A. `bdpprog` — dedicated Sony CLI TX

Canonical r3 file offset:

```text
0x00F5E90C
01 00 00 0A    BEQ common_TX
        ->
00 00 A0 E1    ARM NOP / MOV r0,r0
```

Effect:

```text
cli_boot_print_str always falls through to SerPrintStr -> /dev/drv_uart2
```

No global diagnostic-direct mode is enabled.

### B. Kernel — reset-proof UART policy

The exact M16.R.0257-derived decompressed kernel is linked at `0xC0008000`.

At VA `0xC0008734`:

```text
01 20 13 E2    ANDS r2,r3,#1
        ->
01 20 B0 E3    MOVS r2,#1
```

This forces the existing **disable global log** path regardless of fast-init/U-Boot bit 0.

At VA `0xC000875C`:

```text
02 00 13 E3    TST r3,#2
        ->
00 00 13 E3    TST r3,#0
```

This forces the existing **enable CLI input** path regardless of fast-init/U-Boot bit 1.

Sony may therefore reset `NMS_OUTPUT/NMS_INPUT` to `FF`, `00`, or another value without changing the FrankenSony UART/CLI behavior.

No package boot script writes NAND, and no raw `/dev/mtdblock24` operation is used.

## Reproducible build

Required canonical base:

```text
UPDATA_M16R0258_CLEAN_ROOT_R3.zip
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
```

Required SquashFS tools: project `squashfs-tools-ng 1.0.0` artifact containing `sqfs2tar`, `tar2sqfs`, `sqfsdiff`, `rdsquashfs`.

Build chain:

```sh
mkdir -p work/components work/final

python3 extract_r3_components.py \
  UPDATA_M16R0258_CLEAN_ROOT_R3.zip \
  work/components

python3 build_rootfs_0259.py \
  work/components/rootfs_r3.sqfs \
  /path/to/squashfs-tools-ng \
  work/rootfs_0259.sqfs

python3 repack_4_r3_to_0259.py \
  work/components/4_r3.bin \
  work/rootfs_0259.sqfs \
  work/4_0259_cli.bin

python3 patch_kernel_resetproof.py \
  work/4_0259_cli.bin \
  work/4_0259_resetproof.bin

python3 build_0259_from_r3.py \
  UPDATA_M16R0258_CLEAN_ROOT_R3.zip \
  work/4_0259_resetproof.bin \
  work/final

# Canonical delivery name:
# UPDATA_M16R0259_CLEAN_ROOT_CLI.zip

python3 audit_0259_resetproof.py \
  UPDATA_M16R0258_CLEAN_ROOT_R3.zip \
  UPDATA_M16R0259_CLEAN_ROOT_CLI.zip \
  /path/to/squashfs-tools-ng
```

A clean-room rerun reproduced the final ZIP byte-for-byte.

## Canonical output

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

`bdpprog`:

```text
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5    362dd6cac3be66fbc9d06616576a7846
```

Rootfs:

```text
size   77,791,232
SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

Reset-proof kernel uImage:

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
HCRC   0xC85FE886
DCRC   0xAA07391E
```

MediaTek `4.bin`:

```text
size   80,972,848
SHA256 50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
inner XOR-u32 0xEA71A1B1
```

Main Sony updater:

```text
UPDATE/MSB16-FW.BIN
SHA256 359799e243a9abff82a1e9f9d0327564be27ac58c8630b9119e2775729732241
XOR-u64 0x027A40B7DA58DD19
```

Motherboard branch remains feature-identical apart from version/checksum metadata:

```text
UPDATE/MSB16-FW_MB.BIN
SHA256 d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce
XOR-u64 0xFBE68D5997AE2DB5
```

## Independent audit — PASS

The final audit verifies:

```text
Sony main BIN/ID version/size/XOR                PASS
Sony MB BIN/ID version/size/XOR                  PASS
4.bin size and PIT/BIT layout unchanged          PASS
only BIT payload IDs 14(kernel),17(rootfs) change PASS
4.bin XoRS/SRoX + XOR-u32                        PASS
rootfs semantic diff only bdpprog                PASS
bdpprog direct-CLI-TX instruction                PASS
kernel uImage HCRC/DCRC                          PASS
kernel gzip decompression                        PASS
zImage fixed input window + linker tail          PASS
decompressed kernel delta only two instructions  PASS
clean-room rebuild byte-for-byte                 PASS
```

## Physical acceptance — PASS

The final package is now the canonical production baseline. A true Sony Factory Init was performed after installation, with no manual `NMS_OUTPUT/NMS_INPUT` repair, and the Frank retained:

```text
quiet normal UART
persistent direct-root telnet
Ctrl+C -> visible Password:
bp2012somt80 -> visible Command>
visible service-command output
no former global flood
```

The same result remained after the final AC cold boot.

The next active project gate is **AirPlay FunctionStatus Gate A v5**.
