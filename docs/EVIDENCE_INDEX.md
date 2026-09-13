# Frank evidence index

This index connects current canonical conclusions to repository artifacts and preserved external evidence. Read `docs/CANONICAL_STATE.md` first; filenames alone do not define project state.

## Current restart evidence

Primary accepted baseline checkpoint:

```text
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
```

It records the final physical acceptance of M16.R.0259, including:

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

The active next gate is documented historically by:

```text
docs/worklog/2026-09-12-gateA-runtime.md
```

which closes Gate A v1-v4 and records the pivot to native `bdpprog` FunctionStatus / PARTY surfaces used by Gate A v5.

Earlier decisive UART/CLI worklogs remain valid evidence:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
docs/worklog/2026-09-13-factory-reset-proof-uart-cli-pivot.md
```

The first proves the hidden CLI RX/password state and dedicated direct-TX path physically. The second records the reset-proof kernel-policy pivot and final offline build/audit.

## M16.R.0259 — canonical accepted package

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Classification:

```text
offline build/audit                  PASS
clean-room byte-for-byte rebuild     PASS
normal physical boot                 PASS
AC cold boot                         PASS
Factory Init survival                PASS
post-reset AC cold boot              PASS
CANONICAL PRODUCTION BASELINE        YES
```

### Final `bdpprog`

```text
size    25,946,932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

Persistent CLI-TX patch:

```text
cli_boot_print_str @ VA 0x00F668F8
file offset 0x00F5E90C
01 00 00 0A -> 00 00 A0 E1
```

Effect:

```text
cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2
```

### Final reset-proof kernel

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
HCRC   0xC85FE886
DCRC   0xAA07391E
```

Persistent kernel-policy changes:

```text
VA 0xC0008734
01 20 13 E2 -> 01 20 B0 E3
ANDS r2,r3,#1 -> MOVS r2,#1
=> global log always follows existing disabled path

VA 0xC000875C
02 00 13 E3 -> 00 00 13 E3
TST r3,#2 -> TST r3,#0
=> service CLI input always follows existing enabled path
```

### Final rootfs

```text
size    77,791,232
SHA256  fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

Semantic rootfs delta vs M16.R.0258 r3:

```text
regular file /usr/local/bin/bdpprog differs
```

### Final MediaTek `4.bin`

```text
size    80,972,848
SHA256  50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
inner XOR-u32 0xEA71A1B1
```

Only BIT payload IDs change relative to r3:

```text
14 kernel
17 rootfs
```

PIT/BIT offsets/sizes remain unchanged.

### Final updater members

```text
359799e243a9abff82a1e9f9d0327564be27ac58c8630b9119e2775729732241  UPDATE/MSB16-FW.BIN
 e60b40505f8614a76f61bddd7c763f776178dd9facf1c018882c6d4475912e12  UPDATE/MSB16-FW.ID
 d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce  UPDATE/MSB16-FW_MB.BIN
9962d5beb595c92a9b76ba722e6e4a552eea027646b2841154f370f83e947053  UPDATE/MSB16-FW_MB.ID
```

Stored/recomputed checksums:

```text
main XOR-u64 0x027A40B7DA58DD19
MB   XOR-u64 0xFBE68D5997AE2DB5
```

## Reproducible 0259 tooling

```text
patches/quiet-cli/README.md
patches/quiet-cli/extract_r3_components.py
patches/quiet-cli/build_rootfs_0259.py
patches/quiet-cli/repack_4_r3_to_0259.py
patches/quiet-cli/patch_kernel_resetproof.py
patches/quiet-cli/build_0259_from_r3.py
patches/quiet-cli/audit_0259_resetproof.py
```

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

## Superseded 0259 candidate

The earlier CLI-TX-only candidate is permanently superseded and must not be flashed:

```text
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

Its direct-TX architecture was physically valid, but it still depended on mutable fast-init values for quiet-output/live-input behavior and therefore did not satisfy Factory Init persistence.

## Quiet UART + service CLI physical evidence

The original causal chain remains proved:

```text
fast_init NMS_OUTPUT/NMS_INPUT
 -> U-Boot flags @ physical 0x700080e8
 -> kernel log/input gates
```

Historical runtime proof before the reset-proof firmware:

```text
NMS_OUTPUT = 1 -> global log OFF
NMS_INPUT  = 0 -> service CLI RX ON
```

Read-only RAM probe addresses:

```text
e_cli_enabled       @ 0x01B86FAC
_fgUserEnableInput  @ 0x01B86FB8
cli polling/direct  @ 0x019E2F04
```

State machine physically proved:

```text
2 -> waiting for Ctrl+C
Ctrl+C -> 1
1 -> password stage
bp2012somt80 -> 0 authenticated
```

Direct CLI TX was physically proved independently through:

```text
SerPrintStr -> /dev/drv_uart2
```

with `Command>` and `setreg_rw` output visible while the former menu/UI/kernel avalanche remained absent.

The final 0259 then moved those desired effective behaviors into firmware and physically survived Factory Init without repairing NMS values.

## M16.R.0258 r3 — historical accepted base

Reproducible tooling:

```text
patches/clean-baseline/
```

Canonical package:

```text
UPDATA_M16R0258_CLEAN_ROOT_R3.zip
size    107,023,773
SHA256  54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5     758dab309f2e17cf98173c7a5814b6b8
```

It remains the trusted build base for 0259, but 0259 is now the installed/canonical production baseline.

## Canonical pre-DeepSeek fast-init evidence

Primary preserved backup:

```text
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/

fast_init_param.bin
Drive ID  1Y0q6hbOnNx5rSw-zFnqWfw8fXJtViR1f
size      2,097,152
MD5       34c16c88f773ff911783aa0bb8e72c0f
SHA256    e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e
```

Historical relevant bytes:

| Offset | Role | pre-DeepSeek | altered pre-repair |
|---:|---|---:|---:|
| `+0x142` | `DMS_OUTPUT` | `01` | `00` |
| `+0x143` | `NMS_OUTPUT` | `01` | `00` |
| `+0x144` | `NMS_INPUT` | `01` | `00` |
| `+0x149` | `D_DIAG_MODE` | `00` | `FF` |
| `+0x3E2` | persistent config | `01` | `FF` |
| `+0x3E3` | `FORCE_UPG` | `FF` | `00` |
| `+0x3E5` | `D_USB_CLI_FLAG` | `00` | `FF` |

Do not turn historical raw values into write instructions without native semantic evidence.

## DeepSeek raw-NAND incident

Preserved session:

```text
session ID  ba450eaf-bb63-4878-b41b-eec736737d98
SQLite Drive ID 1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo
```

DeepSeek directly initiated the persistent fast-init divergence and attempted a dangerous whole-partition rewrite. This evidence explains the historical opening of the log/input gates, but no raw-MTD recovery route remains part of the accepted project.

## Permanently closed UART branches

```text
IFCON b_s_key_debug as flood cause   CLOSED
upg_status/dis_log as global repair  CLOSED
Power Mode alone                     CLOSED
Force-UPG alone                      CLOSED
r4 aw2s_* symptom NOPs               REJECTED
raw MTD restore                      PROHIBITED
package zeros as defaults            PROHIBITED
whole 2 MiB / whole 0x420 restore    PROHIBITED
```

## Sony-native registry route

Official service command:

```text
setreg_rw
handler 0x00649d1c
access class 5
credential bp2012somt80
```

Known mapping:

| Registry | Sony name | fast-init offset |
|---:|---|---:|
| 31 | `DMS_OUTPUT` | `+0x142` |
| 32 | `NMS_OUTPUT` | `+0x143` |
| 33 | `NMS_INPUT` | `+0x144` |
| 86 | `FORCE_UPG` | `+0x3E3` |
| 88 | `D_USB_CLI_FLAG` | `+0x3E5` |

The route remains useful diagnostically, but the final 0259 UART/CLI behavior is independent of retained `NMS_OUTPUT/NMS_INPUT` values.

## AirPlay Classic evidence — active workstream

Transport/Shairport Sync 5.5.1: runtime/physical PASS. Native 44.1 kHz: PASS.

Accepted native target:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> native AudioIn/MPC
PARTY LPCM S16 stereo, 4 bytes/frame
FunctionStatus TV=4 / AUDIO=9
```

Primary evidence:

```text
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/airplay/HOST_CONTEXT_BRIDGE.md
docs/worklog/2026-09-12-gateA-runtime.md
```

Gate A v1-v4 are closed. v4 physically proved the standalone-XIF host-context boundary.

**Gate A v5 is now ACTIVE and UNBLOCKED.** It must validate, read-only:

```text
TV    -> FunctionStatus 4
AUDIO -> FunctionStatus 9
```

No PARTY lifecycle or PCM belongs in v5. After v5 closes, proceed to Gate B PARTY lifecycle/source isolation, then Gate C first native PCM.

## Drive/archive policy

Large/proprietary binaries and raw historical material remain in Drive. GitHub `main` is canonical. Drive is exchange/archive, not a competing live state.
