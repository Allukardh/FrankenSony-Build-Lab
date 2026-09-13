# M16.R.0259 — quiet UART + persistent Sony service CLI

This directory reproduces the FrankenSony M16.R.0259 candidate without committing proprietary Sony binaries.

Canonical diagnosis and physical proof:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
```

## Product delta

M16.R.0259 is based on the physically accepted M16.R.0258 r3 package and adds exactly one new functional firmware change:

```text
bdpprog cli_boot_print_str()
  common/suppressed UART TX
        ->
  Sony SerPrintStr() -> /dev/drv_uart2
```

The patch is one ARM instruction at r3 file offset `0x00F5E90C`:

```text
01 00 00 0A    BEQ common_TX
        ->
00 00 A0 E1    NOP / MOV r0,r0
```

Exactly three byte values differ because the second byte is already zero.

This does **not** enable global diagnostic-direct printing, does not call `log_stop`, does not patch `bdpdrv.ko`, and does not write fast-init/NAND.

The physical project registry contract remains separate:

```text
NMS_OUTPUT = 1   # quiet global UART
NMS_INPUT  = 0   # live service-CLI RX
```

## Required inputs

Canonical r3 package:

```text
UPDATA_M16R0258_CLEAN_ROOT_R3.zip
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
```

SquashFS tooling: project CI artifact from `squashfs-tools-ng 1.0.0`, workflow run `34710212496`, artifact `10302728276`.

Required executables in one tools directory:

```text
sqfs2tar
tar2sqfs
sqfsdiff
rdsquashfs
```

## Reproducible build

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
  work/4_0259.bin

python3 build_0259_from_r3.py \
  UPDATA_M16R0258_CLEAN_ROOT_R3.zip \
  work/4_0259.bin \
  work/final

python3 audit_0259_independent.py \
  work/final/UPDATA_M16R0259_FRANK_ROOT_CLI_QUIET.zip \
  work/components/rootfs_r3.sqfs \
  /path/to/squashfs-tools-ng
```

A fresh clean-room rerun of this chain reproduced the canonical candidate ZIP byte-for-byte.

## Canonical offline output

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,057
SHA256  804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
MD5     b99a06a89e06d20dbec7832c1c2f87cc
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

MediaTek `4.bin`:

```text
size   80,972,848
SHA256 db9ccdae3c0678a6e2f9ed0468b286bcc1e23de5f7b43754abd7874d681ba343
inner XOR-u32 0x5E38D891
```

Semantic SquashFS diff against r3 must be exactly:

```text
regular file /usr/local/bin/bdpprog differs
```

## Physical status

The architecture was physically proved in RAM on the real Frank before the persistent firmware build:

```text
quiet global UART                  PASS
Ctrl+C received                    PASS
bp2012somt80 accepted              PASS
Command> through direct CLI TX     PASS
setreg_rw response visible         PASS
normal menu operation flood absent PASS
telnet root                        PASS
```

The packaged M16.R.0259 candidate itself remains `OFFLINE PASS / PHYSICAL PENDING` until installed and cold-boot accepted.

## Factory Init caveat

A true Sony Factory Init can change persistent fast-init values. M16.R.0259 intentionally does not auto-write those registers.

After a true Factory Init, re-read `NMS_OUTPUT` and `NMS_INPUT`; if needed restore only through Sony-native `setreg_rw`:

```text
setreg_rw w NMS_OUTPUT 1
setreg_rw w NMS_INPUT 0
```

then read back and perform a true AC cold boot.
