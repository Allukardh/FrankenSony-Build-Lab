# Frank evidence index

This index connects current canonical conclusions to repository artifacts and preserved external evidence. Read `docs/CANONICAL_STATE.md` first; filenames alone do not define project state.

## Current restart evidence

Primary checkpoint:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
```

It records the complete chain from the quiet-UART cold-boot repair through physical proof of hidden CLI RX/password state, Sony direct CLI TX, the separation from diagnostic-direct printing, the final one-instruction persistent design and the M16.R.0259 offline build/audit.

Reproducible 0259 tooling:

```text
patches/quiet-cli/README.md
patches/quiet-cli/extract_r3_components.py
patches/quiet-cli/build_rootfs_0259.py
patches/quiet-cli/repack_4_r3_to_0259.py
patches/quiet-cli/build_0259_from_r3.py
patches/quiet-cli/audit_0259_independent.py
```

Earlier worklogs remain evidence for their specific gates, but their conclusions are superseded where the current worklog says so. In particular, `2026-09-13-quiet-uart-baseline-acceptance.md` remains valid for quiet cold boot + telnet PASS but its provisional conclusion that the service CLI was unavailable under `NMS_OUTPUT=1` is false.

## M16.R.0259 candidate — current package evidence

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,057
SHA256  804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
MD5     b99a06a89e06d20dbec7832c1c2f87cc
```

Final `bdpprog`:

```text
size    25,946,932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5     362dd6cac3be66fbc9d06616576a7846
```

0259 rootfs:

```text
size    77,791,232
SHA256  fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

0259 MediaTek `4.bin`:

```text
size    80,972,848
SHA256  db9ccdae3c0678a6e2f9ed0468b286bcc1e23de5f7b43754abd7874d681ba343
inner XOR-u32 0x5E38D891
rootfs id17 @ 0x002C9950
```

Final updater members:

```text
cc3295944f9b32828c652ed6fcddc0fced12bf27612a0ac5eaab890831d07526  UPDATE/MSB16-FW.BIN     82,810,144
7290c4e3703f08eb564feb763ee0ca363827f75469f699a87ceb3c1f86e85bf5  UPDATE/MSB16-FW.ID             160
d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce  UPDATE/MSB16-FW_MB.BIN  26,424,128
9962d5beb595c92a9b76ba722e6e4a552eea027646b2841154f370f83e947053  UPDATE/MSB16-FW_MB.ID          160
```

Stored/recomputed checksums:

```text
main XOR-u64 0xD4D3CE715116BADA
MB   XOR-u64 0xFBE68D5997AE2DB5
```

Independent offline audit:

```text
main BIN/ID version/size/XOR        PASS
MB BIN/ID version/size/XOR          PASS
embedded 4.bin                      PASS
inner XoRS/SRoX + XOR-u32           PASS
rootfs id17/offset/hash             PASS
final bdpprog hash                  PASS
bdpdrv official hash                PASS
franktel hash/content               PASS
ARM CLI-direct-TX instruction       PASS
SquashFS semantic diff only bdpprog PASS
```

A fresh end-to-end clean-room rerun of `patches/quiet-cli/` reproduced the candidate ZIP byte-for-byte.

Classification:

```text
0259 offline build/audit = PASS
0259 real-device package acceptance = PENDING
```

## Quiet UART + persistent service CLI — physical evidence

### Persistent fast-init contract currently on Frank

```text
DMS_OUTPUT = 0   left untouched
NMS_OUTPUT = 1   quiet global output
NMS_INPUT  = 0   live service CLI input
```

Physical cold boot after native `NMS_OUTPUT 0 -> 1`:

```text
early boot / ARM2 / U-Boot output
normal boot mode
write dram: SBDV
UART quiet thereafter
```

Normal remote/menu operation no longer emits the former global kernel/userspace/UI/playback/ACFG/`aw2s_*` flood. Root telnet remains PASS.

### Hidden CLI RX/password proof

Exact `bdpprog` userspace state:

```text
e_cli_enabled       @ 0x01B86FAC
_fgUserEnableInput  @ 0x01B86FB8
cli polling/direct  @ 0x019E2F04
```

State machine:

```text
2 -> waiting for Ctrl+C
Ctrl+C -> 1
1 -> password stage
bp2012somt80 accepted -> 0
```

Read-only physical ptrace probe:

```text
frank_cli_probe
size    3260
SHA256  6e73edb9b78b523078d4fd22b0ff6fd072a5c0bbcdc43fe4b31453de91bdb412
MD5     3073cfa6cea65586632ce91ff3f10734
```

After silent Ctrl+C:

```text
e_cli_enabled       = 1
_fgUserEnableInput  = 1
polling_print       = 0
```

After entering `bp2012somt80`:

```text
e_cli_enabled       = 0
_fgUserEnableInput  = 1
polling_print       = 0
```

Thus `NMS_OUTPUT=1` does not kill RX; it suppresses the CLI's ordinary TX route.

### Direct CLI TX proof

Built-in `log_stop` showed `Command>` but also leaked limited `lirc`/CEC diagnostics because it couples CLI direct printing with a separate diagnostic-direct mode.

After `log_stop_fn` silenced the port again, a RAM-only experiment changed only the CLI polling/direct-TX byte. Physical result:

```text
Enter -> Command> visible
setreg_rw r NMS_OUTPUT -> response visible
extensive menu/control operation -> former flood absent
```

Therefore this architecture is PHYSICAL PASS:

```text
NMS_OUTPUT=1
NMS_INPUT=0
cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2
```

The temporary `frank_cli_poll` helper's printed PEEK values `0xfffffff2` are invalid due to an ARM raw-ptrace diagnostic-read ABI bug (`-EFAULT`); its POKEDATA operation is separate and its physical effect was proved behaviorally. Do not use that helper as a reader. `frank_cli_probe` is the accepted read-only state reader.

## Final persistent CLI patch evidence

Canonical r3 function:

```text
cli_boot_print_str @ VA 0x00F668F8
file offset 0x00F5E90C
```

Preimage/postimage:

```text
01 00 00 0A   ARM BEQ common_TX
        ->
00 00 A0 E1   ARM NOP / MOV r0,r0
```

The fall-through path reaches Sony `SerPrintStr -> /dev/drv_uart2`.

No `d_diag_printf` global redirect is enabled. No `log_stop` persistence is required.

## M16.R.0258 r3 — accepted installed base

Reproducible tooling:

```text
patches/clean-baseline/
```

Physical result:

```text
TCP/23 -> direct root #
```

Identities:

```text
bdpprog
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b

rootfs
size   77,791,232
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b

4.bin
size   80,972,848
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53

UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

r1/r2 are rejected. r4 was never flashed and is rejected because it suppresses two `aw2s_*` symptoms instead of solving the global gate.

## Canonical pre-DeepSeek physical fast-init backup

Permanent source:

```text
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/

fast_init_param.bin
Drive ID  1Y0q6hbOnNx5rSw-zFnqWfw8fXJtViR1f
size      2,097,152
MD5       34c16c88f773ff911783aa0bb8e72c0f
SHA256    e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e
```

Auxiliary old-pendrive fast-init:

```text
Drive ID  15-wRa4zqTybcIE-N75vOnXDgaFzwkqFC
MD5       1f19a444830caef5d43eff779f7c4027
SHA256    4989ba9420670726e9f98e220b299bd282d10dedc64a782ea347a95cc7db4a0f
```

The old pendrive is rejected as a complete backup because of deterministic repeated erase-block corruption, but intact regions independently match canonical config/MCU regions byte-for-byte.

Historical pre-repair current dump:

```text
fast_init_param_before_keydebug.bin
Drive ID 11n3ilZiE_SBVTca05e21pCu-foN4aB_6
MD5      45b87de59216248daf2853f6180e8645
SHA256   92b7c070452f623d72ee827c88888f816c748391a0de658c0a399df89d498cb0
```

This file predates the later native `NMS_OUTPUT=1` write and is no longer the exact current partition image.

## Critical historical bytes

| Offset | Role | Canonical pre-DeepSeek | altered pre-repair |
|---:|---|---:|---:|
| `+0x142` | `DMS_OUTPUT` | `01` | `00` |
| `+0x143` | `NMS_OUTPUT` | `01` | `00` |
| `+0x144` | `NMS_INPUT` | `01` | `00` |
| `+0x149` | `D_DIAG_MODE` | `00` | `FF` |
| `+0x3E2` | persistent config | `01` | `FF` |
| `+0x3E3` | `FORCE_UPG` | `FF` | `00` |
| `+0x3E5` | `D_USB_CLI_FLAG` | `00` | `FF` |
| `+0x3E7` | persistent config | `00` | `00` |
| `+0x3E8` | persistent config | `10` | `10` |

Do not turn raw historical values into write instructions without native semantic evidence.

## DeepSeek raw-NAND incident

Preserved session:

```text
session ID  ba450eaf-bb63-4878-b41b-eec736737d98
SQLite Drive ID 1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo
```

Proved raw operations include modifications of `+0x142/+0x143/+0x144/+0x3E3/+0x3E5` and a dangerous whole-partition rewrite that hung and required forced power removal.

Correct causality boundary: DeepSeek directly initiated the persistent fast-init divergence; Sony's own managed-record lifecycle also writes/synchronizes the 0x420 records, so not every later differing byte may be attributed to one raw DD operation.

## Permanently closed UART false branches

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

Physical key-debug read-only result:

```text
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
```

Official `bdpdrv.ko` remains unmodified:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
Drive ID 1wpFxYg5OtGv0_zYj5zulnm9Iq6BdgZGo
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

No raw `/dev/mtdblock24` write belongs to the accepted repair path.

## Factory Init boundary

A true Sony Factory Init can leave relevant fast-init fields at `FF`. U-Boot tests equality to `1`; therefore `FF` behaves like `0` for the normal log/input gates.

M16.R.0259 deliberately does not auto-write persistent configuration. After Factory Init, re-read `NMS_OUTPUT/NMS_INPUT` and restore the project contract only if necessary through native `setreg_rw`.

## AirPlay Classic evidence

Classic transport/Shairport Sync 5.5.1: runtime/physical PASS. Native 44.1 kHz: PASS.

Accepted native target:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> native AudioIn/MPC
PARTY LPCM S16 stereo, 4 bytes/frame
FunctionStatus TV=4 / AUDIO=9
```

Primary repository evidence:

```text
diagnostics/xif-party-probe/REVERSE_NOTES.md
docs/airplay/HOST_CONTEXT_BRIDGE.md
docs/worklog/2026-09-12-gateA-runtime.md
```

Gate A v5 remains runtime-held only until M16.R.0259 physical acceptance.

## Drive/archive policy

Large/proprietary binaries and raw historical material remain in Drive. GitHub `main` is canonical. Drive is exchange/archive, not a competing live state.
