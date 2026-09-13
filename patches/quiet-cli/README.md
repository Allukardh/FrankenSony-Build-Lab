# M16.R.0259 — reset-proof quiet UART + persistent Sony service CLI

This directory reproduces the **final pre-flash M16.R.0259 candidate**. It supersedes the earlier CLI-TX-only 0259 candidate (`SHA256 804886a0...`), which must not be flashed.

Canonical diagnosis and physical proof:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
docs/worklog/2026-09-13-factory-reset-proof-uart-cli-pivot.md
```

## Product target

M16.R.0259 is based on the physically accepted M16.R.0258 r3 package and makes the three Frank service-access properties independent of Sony Factory Init persistent values:

```text
1. direct-root telnet TCP/23 remains persistent
2. global/kernel/userspace UART flood remains disabled
3. Sony service CLI remains reachable by Ctrl+C/password and has visible dedicated TX
```

The current Frank already physically proved the effective runtime state:

```text
NMS_OUTPUT = 1 -> global log OFF
NMS_INPUT  = 0 -> service CLI RX ON
```

and physically proved direct CLI TX in RAM:

```text
cli_boot_print_str() -> SerPrintStr() -> /dev/drv_uart2
```

0259 persists those **behaviors**, not the fast-init register values themselves.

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

The original branch stores `1` and selects the existing **disable log** path when bit 0 is present. `MOVS r2,#1` forces that same branch/state regardless of fast-init/U-Boot bit 0.

At VA `0xC000875C`:

```text
02 00 13 E3    TST r3,#2
        ->
00 00 13 E3    TST r3,#0
```

The original EQ branch stores `1` in the CLI-input enable state when bit 1 is absent. `TST r3,#0` forces EQ and therefore the existing **enable CLI input** path regardless of fast-init/U-Boot bit 1.

This is intentionally different from raw NAND repair: Sony may reset `NMS_OUTPUT/NMS_INPUT` to `FF`, `00`, or another value; the firmware behavior remains quiet-log + live-CLI-RX.

## Why this survives Factory Init

Historical evidence proved a Sony Factory Init can leave these fast-init fields at `FF`. U-Boot tests equality to `1`, so the earlier design could lose the quiet state after reset even though the CLI-TX patch remained in firmware.

The reset-proof kernel still allows U-Boot to read/pass the persistent values normally, but ignores those two bits **only at the final kernel policy decisions**. Therefore Factory Init no longer requires a repair write to `fast_init_param` for the FrankenSony UART/CLI feature.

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

# Rename the resulting updater ZIP to the canonical delivery name:
# UPDATA_M16R0259_CLEAN_ROOT_CLI.zip

python3 audit_0259_resetproof.py \
  UPDATA_M16R0258_CLEAN_ROOT_R3.zip \
  UPDATA_M16R0259_CLEAN_ROOT_CLI.zip \
  /path/to/squashfs-tools-ng
```

A clean-room rerun reproduced the final ZIP byte-for-byte.

## Canonical offline output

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

## Independent offline audit — PASS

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

## Physical status

The **behavioral components** were individually proved on the real Frank before this package:

```text
NMS_OUTPUT=1 -> quiet global UART             PHYSICAL PASS
NMS_INPUT=0  -> Ctrl+C / CLI RX              PHYSICAL PASS
bp2012somt80 authentication                   PHYSICAL PASS
CLI direct TX through SerPrintStr             PHYSICAL PASS
Command> and setreg_rw output visible         PHYSICAL PASS
menu/source/volume global flood absent        PHYSICAL PASS
direct-root telnet                            PHYSICAL PASS
```

The final reset-proof 0259 package itself is:

```text
OFFLINE BUILD/AUDIT PASS
PHYSICAL NORMAL-BOOT ACCEPTANCE PENDING
PHYSICAL FACTORY-INIT ACCEPTANCE PENDING
```

Final acceptance requires update -> normal boot -> true AC cold boot -> Sony Factory Init -> network restoration if necessary -> quiet UART + telnet + Ctrl+C/password/Command> -> final AC cold boot, **without manually repairing NMS_OUTPUT/NMS_INPUT**.
