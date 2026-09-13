# Frank evidence index

This index connects current canonical conclusions to repository artifacts and preserved external evidence. Read `docs/CANONICAL_STATE.md` first; filenames alone do not define current project state.

## Current restart evidence — fast-init baseline/restoration

Primary current checkpoint:

```text
docs/worklog/2026-09-13-fast-init-four-way-baseline-forensics.md
```

It supersedes only the **backup-provenance/restoration-scope interpretation** in:

```text
docs/worklog/2026-09-13-fast-init-uart-gate-native-repair.md
```

The earlier worklog remains authoritative for the U-Boot -> kernel gate, native Sony registry route, `setreg_rw` syntax and service access unless contradicted by later evidence.

### Canonical pre-DeepSeek physical backup

Permanent source of truth:

```text
Drive folder:
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/

fast_init_param.bin
Drive ID  1Y0q6hbOnNx5rSw-zFnqWfw8fXJtViR1f
size      2,097,152
MD5       34c16c88f773ff911783aa0bb8e72c0f
SHA256    e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e

kernel_1.bin
Drive ID  12y0dwzhWnUXCiGfAsdAk_u1rCzgpFIoD
size      3,145,728
```

**Do not demote this backup from old terminal-log chronology.** It is the operator-confirmed final trusted pre-DeepSeek snapshot and is now corroborated by the recovered old pendrive.

### Old unreliable pendrive — auxiliary corroboration

```text
subfolder: pen_drive_old/

fast_init_param.bin
Drive ID  15-wRa4zqTybcIE-N75vOnXDgaFzwkqFC
MD5       1f19a444830caef5d43eff779f7c4027
SHA256    4989ba9420670726e9f98e220b299bd282d10dedc64a782ea347a95cc7db4a0f

kernel_1.bin
Drive ID  1kY3h81eHbVAu8cQF76rGrGGFZEeqvbW6
size      0
```

The old fast-init differs from canonical by 1,984 bytes, all explained by eight erroneous repetitions of its first 128 KiB erase-block. Its intact config/MCU-bearing regions match canonical byte-for-byte. Classification:

```text
complete backup = REJECTED bad-media capture
intact regions  = ACCEPTED corroborating evidence
```

### Current physical fast-init

```text
file      fast_init_param_before_keydebug.bin
Drive ID  11n3ilZiE_SBVTca05e21pCu-foN4aB_6
size      2,097,152
MD5       45b87de59216248daf2853f6180e8645
SHA256    92b7c070452f623d72ee827c88888f816c748391a0de658c0a399df89d498cb0
```

Canonical vs current:

```text
410 physical differing bytes
= 205 logical bytes in first Sony 0x420 config record
+ same 205 bytes mirrored at +0x100000
28 diff regions = 14 mirrored pairs
no differences outside the mirrored config records
```

Thus the current problem is persistent Sony configuration state, not arbitrary whole-partition corruption.

### Official M16.R.0257 updater pseudo-fast-init object

```text
size    1,068,108 (0x104C4C)
SHA256  b89d694cf8230d45a6fe0166d219a051971c19c78e9b74da6b11084c4a15b348
```

It is not a persistent-default image. It is effectively one MiB of zero padding plus the official `internal_mcu` payload at `+0x100000`. Never infer low-offset factory values from its zeros.

### Critical four-way bytes

| Offset | Role | Canonical | Old pen | Current |
|---:|---|---:|---:|---:|
| `+0x142` | `DMS_OUTPUT` | `01` | `01` | `00` |
| `+0x143` | `NMS_OUTPUT` | `01` | `01` | `00` |
| `+0x144` | `NMS_INPUT` | `01` | `01` | `00` |
| `+0x149` | `D_DIAG_MODE` | `00` | `00` | `FF` |
| `+0x3E2` | persistent config | `01` | `01` | `FF` |
| `+0x3E3` | `FORCE_UPG` | `FF` | `FF` | `00` |
| `+0x3E5` | `D_USB_CLI_FLAG` | `00` | `00` | `FF` |
| `+0x3E7` | persistent config | `00` | `00` | `00` |
| `+0x3E8` | persistent config | `10` | `10` | `10` |

## DeepSeek raw-NAND incident evidence

Preserved Cherry session:

```text
session ID  ba450eaf-bb63-4878-b41b-eec736737d98
SQLite snapshot Drive ID 1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo
```

Proved historical raw operations include:

```text
seek=995 / +0x3E3 -> 01

whole-partition sequence:
  read mtd24 -> fip.bin
  patch fip.bin +0x3E3
  dd fip.bin -> /dev/mtdblock24 bs=131072

later raw zeroing attempts:
  +0x142
  +0x143
  +0x144
  +0x3E3
  +0x3E5
```

The whole-partition write hung, resisted Ctrl+C and required forced power removal. These critical offsets are among today's canonical-vs-current deltas.

Do not overclaim that all 205 logical changed bytes are direct DD corruption: Sony itself persists/synchronizes the whole `0x420` record and no intermediate `fip.bin` snapshot survived for full causal reconstruction.

## Global UART gate — accepted

Exact official M16.R.0257 U-Boot -> kernel chain:

```text
if fast_init_param[0x143] == 1: flags |= 1
if fast_init_param[0x144] == 1: flags |= 2
write flags -> physical 0x700080e8

kernel VA 0xfd0080e8:
bit 0 = 1 -> disable log
bit 1 = 1 -> disable cli input
```

Canonical pre-DeepSeek `01/01` produces quiet UART; current `00/00` produces `enable log` + `enable cli input`.

Primary worklogs:

- `docs/worklog/2026-09-13-uart-global-log-gate-forensics.md`
- `docs/worklog/2026-09-13-fast-init-uart-gate-native-repair.md`
- `docs/worklog/2026-09-13-fast-init-four-way-baseline-forensics.md`

## Closed UART false branches

### IFCON key-debug — CLOSED

Physical read-only result:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

Official `bdpdrv.ko`:

```text
SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
Drive ID 1wpFxYg5OtGv0_zYj5zulnm9Iq6BdgZGo
```

`b_s_key_debug` is not the global UART cause.

### `upg_status` — CLOSED

Current physical vs canonical pre-incident:

```text
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
bytes different = 0
```

Do not use `dis_log` as a repair.

Also closed:

- Power Mode alone;
- Force-UPG alone as global UART gate;
- r4 two-NOP `aw2s_*` suppression;
- direct key-debug patches;
- package zeros as physical defaults;
- raw MTD restore.

## Sony-native registry repair route — accepted offline

Exact official mapping:

| Registry | Sony name | fast-init offset |
|---:|---|---:|
| `0x1F` / 31 | `DMS_OUTPUT` | `+0x142` |
| `0x20` / 32 | `NMS_OUTPUT` | `+0x143` |
| `0x21` / 33 | `NMS_INPUT` | `+0x144` |
| `0x56` / 86 | `FORCE_UPG` | `+0x3E3` |
| `0x58` / 88 | `D_USB_CLI_FLAG` | `+0x3E5` |

Official `bdpprog`:

```text
d_rw_registry @ 0x00795c58
service command: setreg_rw
handler: 0x00649d1c
access class: 5
syntax:
  setreg_rw r <ITEM>
  setreg_rw w <ITEM> <VALUE>
```

Service credential:

```text
bp2012somt80
```

No persistent write has been authorized yet.

## Clean-baseline r3 — PHYSICAL PASS

Reproducible tooling:

```text
patches/clean-baseline/patch_clean_root_telnet.py
patches/clean-baseline/repack_mtk_clean.py
patches/clean-baseline/build_clean_sony.py
patches/clean-baseline/audit_final_independent.py
```

Design:

```text
bdpprog command slot: /bin/franktel &
/bin/franktel -> exec /usr/sbin/telnetd -l /bin/sh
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

r1/r2 are permanently rejected. r4 was never flashed and is rejected because it suppresses symptoms instead of restoring the global gate.

## AirPlay Classic transport — accepted

- `runtime/frank-airplay-test5.sh`
- `.github/workflows/frank-shairport-551-classic-test5.yml`

Frozen identities:

```text
TEST5 artifact SHA256 c965e31d643fd78150f105475b509fa759e55a22e02cae751320e1e2532afb5e
TEST5 config   SHA256 1e2f48999b9eb642bac0ec8b44c4057a0d777306e912001f186a3189508301db
```

Classic protocol/mDNS/TLS/PIN/Apple-Challenge investigation is closed without contradictory evidence. Native 44.1 kHz is solved.

## Native audio architecture

Primary repository evidence:

- `diagnostics/xif-party-probe/REVERSE_NOTES.md`
- `docs/airplay/HOST_CONTEXT_BRIDGE.md`
- `docs/worklog/2026-09-12-gateA-runtime.md`

Accepted conclusions:

```text
PB_MEDIA_AUDIO_PARTY = 29
PARTY -> native AudioIn/MPC
PARTY skips physical-input switch
PARTY LPCM = S16 stereo, 4 bytes/frame
PARTY supports native 44.1 kHz
FunctionStatus TV=4 / AUDIO=9
```

EffectSound remains lab evidence only and is superseded as product architecture.

## Gate A v5 — ready, runtime held

Sources:

- `diagnostics/function-status-probe/frank_func_status_mem.c`
- `diagnostics/function-status-probe/README.md`
- `.github/workflows/frank-func-status-v5.yml`

Safety markers:

```text
PROCESS_WRITE_CAPABILITY=NONE
PTRACE_USAGE=NONE
HARDCODED_STATUS_ADDRESS=NONE
```

Gate A waits only for final clean-baseline fast-init restoration and cold-boot acceptance.

## Immediate physical next step — READ ONLY

On current verbose UART:

```text
Ctrl+C
Password: bp2012somt80
setreg_rw r DMS_OUTPUT
setreg_rw r NMS_OUTPUT
setreg_rw r NMS_INPUT
setreg_rw r D_USB_CLI_FLAG
setreg_rw r FORCE_UPG
```

Expected current values from the physical raw dump:

```text
DMS_OUTPUT      0
NMS_OUTPUT      0
NMS_INPUT       0
D_USB_CLI_FLAG  255 / 0xFF
FORCE_UPG       0
```

**No `setreg_rw w` yet.** After the native readback, decide the exact understood restoration set, resolve any value-semantics nuance (especially `FORCE_UPG`), obtain explicit operator authorization, then perform native repair + readback + true cold boot.

After PASS:

```text
FunctionStatus Gate A v5
 -> native PARTY Gate B
 -> AirPlay product integration
```

## Drive/archive policy

Large/proprietary binaries and raw historical material remain in Google Drive. GitHub `main` is canonical. Drive is artifact exchange + raw historical archive, not a competing live changelog.
