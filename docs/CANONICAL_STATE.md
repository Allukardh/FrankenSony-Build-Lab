# Frank — canonical current state

**Canonical scope:** current ChatGPT-led engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical state:** clean M16.R.0258 **r3** updater accepted normally; direct-root telnet TCP/23 is **PHYSICAL PASS**; Sony UI/runtime remains M16.R.0257-derived.  
**Firmware/rootfs state:** r3 is clean and audited.  
**Final clean-baseline state:** **PENDING fast-init native restoration + cold-boot acceptance**. The physical pre-DeepSeek baseline is now canonically identified and four-way forensics are closed enough to proceed through a read-only native registry gate.  
**Rejected:** r1, r2, never-flashed r4 UI-trace suppression, raw MTD repair, package-zero-as-default reasoning.  
**Product goal:** AirPlay Classic through the native Sony audio path, exclusively on user-selected AUDIO.  
**Active gate:** read-only Sony service-registry confirmation of five known registers -> review exact restoration set -> explicit operator authorization -> native persistent repair -> cold-boot acceptance -> Gate A v5.

> **Restart point:** read this file, then `docs/worklog/2026-09-13-fast-init-four-way-baseline-forensics.md`. That worklog fixes backup provenance permanently and supersedes only the provenance/restoration-scope portions of the earlier fast-init worklog. Do not return to IFCON key-debug, `upg_status`, individual `aw2s_*` suppression, guessed/raw MTD repair, or official-package zeros as persistent defaults.

## 1. Baseline/product definition

The baseline we are canonizing is explicitly:

```text
Sony M16.R.0257-derived runtime/files
+ project updater version M16.R.0258
+ clean persistent direct-root telnet only
+ normal/original Frank persistent state
- no accepted DeepSeek legacy state
```

This is the state from which all future product work, beginning with AirPlay, must proceed.

Current r3 telnet design:

```text
bdpprog command slot: /bin/franktel &

/bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Physical result:

```text
TCP/23 -> direct root #
no username/password
```

Canonical r3 identities:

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
inner XOR-u32 0x0D9F8D55

UPDATA_M16R0258_CLEAN_ROOT.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

Classification:

```text
r3 firmware/rootfs build+audit = PASS
r3 telnet/root physical       = PASS
physical pre-DeepSeek baseline= CANONICALIZED
UART cause                    = PROVED
native repair route           = OFFLINE PROVED
persistent restoration        = PENDING AUTHORIZED EXECUTION
final clean baseline          = PENDING COLD-BOOT ACCEPTANCE
```

## 2. AirPlay/product state

AirPlay Classic transport is already **RUNTIME/PHYSICAL PASS** with Shairport Sync 5.5.1. Native 44.1 kHz is solved.

Target architecture remains:

```text
AirPlay/Shairport PCM
 -> Sony PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

Source policy:

```text
FunctionStatus 4 = TV
FunctionStatus 9 = AUDIO
```

AirPlay must be audible only when the user manually selects AUDIO; no automatic source switching. Gate A v5 is ready but held until clean-baseline acceptance.

## 3. Proven original UART behavior

Physical reference:

```text
BDV-E2100_boot_115200(COMO ERA).txt
```

Original Frank prints low-level/preloader/ARM2 boot output and then becomes quiet. It does **not** remain a permanent Linux/userspace diagnostic console.

Altered current state exposes:

```text
enable log
enable cli input
kernel/module startup
bdpprog/playback/ACFG/UI traces
aw2s_input_key / aw2s_input_kongge while operating Frank
Ctrl+C -> Sony Password/service path
```

The trace callsites are original Sony code. Their exposure is a symptom of the global gate, not code to NOP.

## 4. False UART branches — CLOSED

### IFCON key-debug

Physical r3 read-only probe of official `bdpdrv.ko`:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
RC=0
```

`b_s_key_debug` is not the UART flood cause.

### `upg_status`

Current physical `upg_status` equals the trusted pre-incident backup byte-for-byte:

```text
MD5    fab6ff1f924b42824ca76cfada42ef16
SHA256 8f8875d82404320349e4b51aebb7db4d0ac3150d237189a52f8d28fe23d2199e
bytes different = 0
```

Do not use `dis_log` or write this partition as a repair.

Also closed:

- `Power Mode` alone;
- Force-UPG alone as the global UART cause;
- r4 two-NOP `aw2s_*` suppression;
- direct `bdpdrv.ko` key-debug patches;
- raw `/dev/mtdblock24` restoration.

## 5. Global UART gate — CAUSAL CHAIN PROVED

Exact official M16.R.0257 U-Boot reads persistent fast-init bytes and constructs the word written to:

```text
0x700080e8
```

Relevant normal-boot logic:

```text
flags = 0
if fast_init_param[0x143] == 1: flags |= 1
if fast_init_param[0x144] == 1: flags |= 2
write flags -> 0x700080e8
```

Exact official kernel consumes the same word through VA:

```text
0xfd0080e8
```

Semantics:

```text
bit 0 = 1 -> disable log
bit 0 = 0 -> enable log

bit 1 = 1 -> disable cli input
bit 1 = 0 -> enable cli input
```

Therefore:

```text
CANONICAL PRE-DEEPSEEK
+0x143 = 01
+0x144 = 01
 -> flags 0x03
 -> disable log + disable CLI
 -> original quiet UART

CURRENT
+0x143 = 00
+0x144 = 00
 -> flags 0x00
 -> enable log + enable CLI
 -> current verbose UART/service input
```

This explains the whole observed symptom set and why firmware/rootfs replacement alone did not repair it.

## 6. Backup provenance — PERMANENT CANONICAL RULE

Canonical physical pre-DeepSeek backup:

```text
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
  NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/
```

The files in the **root of this folder** are the final trusted backup made before DeepSeek modifications.

Canonical `fast_init_param.bin`:

```text
Drive ID  1Y0q6hbOnNx5rSw-zFnqWfw8fXJtViR1f
size      2,097,152
MD5       34c16c88f773ff911783aa0bb8e72c0f
SHA256    e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e
```

The same root backup has a valid 3 MiB `kernel_1.bin` (Drive ID `12y0dwzhWnUXCiGfAsdAk_u1rCzgpFIoD`).

The older unreliable pendrive is preserved only as auxiliary evidence at:

```text
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/pen_drive_old/
```

Its `kernel_1.bin` is 0 bytes, which was the operator's original reason for rejecting that backup.

Old-pendrive `fast_init_param.bin`:

```text
Drive ID  15-wRa4zqTybcIE-N75vOnXDgaFzwkqFC
MD5       1f19a444830caef5d43eff779f7c4027
SHA256    4989ba9420670726e9f98e220b299bd282d10dedc64a782ea347a95cc7db4a0f
```

**Do not reopen this provenance dispute from old log chronology alone.** Root `34c16...` is the canonical pre-DeepSeek baseline unless future byte-level contradictory evidence appears.

## 7. Fourth-proof result — old pendrive corroborates canonical baseline

Direct old `1f19...` vs canonical `34c16...` comparison found 1,984 differing bytes, but the pattern is deterministic bad-media/output corruption, not a second valid Frank state.

The useful regions match exactly:

```text
0x000000..0x01FFFF    exact match
0x100000..0x11FFFF   exact match
first 0x420 config    exact match
mirrored 0x420 config exact match
```

Every difference is explained by eight erroneous copies of the first 128 KiB erase-block at:

```text
0x080000  0x0A0000  0x140000  0x160000
0x180000  0x1A0000  0x1C0000  0x1E0000
```

The copied block has 248 non-`FF` bytes:

```text
8 * 248 = 1,984 differences
```

Thus `pen_drive_old` is **rejected as a complete backup but accepted as independent corroboration**: wherever it is not corrupted, it confirms the canonical root backup byte-for-byte.

## 8. Four-way fast-init comparison

The four evidence layers are now:

```text
1. CANONICAL physical pre-DeepSeek
   MD5 34c16c88f773ff911783aa0bb8e72c0f

2. AUXILIARY old pendrive
   MD5 1f19a444830caef5d43eff779f7c4027
   useful regions corroborate #1; media corruption elsewhere

3. CURRENT physical state (2026-09-13)
   MD5 45b87de59216248daf2853f6180e8645
   SHA256 92b7c070452f623d72ee827c88888f816c748391a0de658c0a399df89d498cb0

4. OFFICIAL M16.R.0257 updater payload
   pseudo fast-init object SHA256 b89d694cf8230d45a6fe0166d219a051971c19c78e9b74da6b11084c4a15b348
```

Layer #4 is **not** a persistent-default image. It is effectively 1 MiB zero-padding plus the official `internal_mcu` payload at `+0x100000`. Package zeros at low fast-init offsets must never again be treated as factory values.

## 9. Current vs canonical — exact structure of the 410-byte delta

Canonical `34c16...` vs current `45b87...`:

```text
410 physical differing bytes
28 contiguous diff regions
```

These are exactly:

```text
205 logical differing bytes in first Sony 0x420 configuration record
+
the same 205 bytes mirrored at +0x100000
```

First-copy diff regions:

```text
0x001
0x068-0x06A
0x071-0x09F
0x0B0-0x0BF
0x13B
0x142-0x144
0x148-0x149
0x15A-0x1B5
0x2FD-0x307
0x3E2-0x3E3
0x3E5
0x3F9-0x3FB
0x3FF-0x414
0x41B
```

The same regions recur at `+0x100000`.

**No current-vs-canonical difference exists outside the two mirrored config records.** The `internal_mcu` region is not part of the current divergence.

This means fast-init is structurally coherent. Do not describe the entire 2 MiB partition as corrupted.

## 10. Known critical bytes — canonical physical targets

| Offset | Sony/known role | Canonical `34c16` | Old pen `1f19` | Current `45b87` |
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

The old auxiliary copy therefore also removes the earlier uncertainty around raw pre-DeepSeek `FORCE_UPG/+0x3E3`: both physical captures agree on `FF`. This is a baseline fact, not yet a write instruction.

## 11. DeepSeek historical mutation — PROVED, with causality boundary

Preserved Cherry SQLite session:

```text
ba450eaf-bb63-4878-b41b-eec736737d98
snapshot Drive ID 1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo
```

Historical evidence proves DeepSeek instructed/executed raw fast-init modifications, including:

```text
seek=995 (+0x3E3) -> 01
```

and then the dangerous whole-partition sequence:

```text
dd if=/dev/mtdblock24 of=/mnt/sda1/fip.bin bs=4096
patch fip.bin +0x3E3
dd if=/mnt/sda1/fip.bin of=/dev/mtdblock24 bs=131072
```

The full write hung, resisted `Ctrl+C`, produced black-screen/NET state and required forced power removal. After reboot the abnormal verbose UART/service behavior was present.

Later DeepSeek also instructed raw zeroing attempts at:

```text
+0x142
+0x143
+0x144
+0x3E3
+0x3E5
```

Those critical offsets are real canonical-vs-current deltas today.

However, do **not** claim all 205 logical differing bytes were individually produced by raw DD. Sony itself manages and mirrors the entire `0x420` persistent record, and no intermediate `fip.bin` snapshot survived in Drive to reconstruct every transition. Correct statement:

```text
DeepSeek directly initiated persistent fast-init divergence and changed critical registers;
normal Sony persistence/lifecycle also synchronized or updated additional fields.
```

## 12. Sony-native registry path — OFFLINE PROVED

Exact official `bdpdrv.ko` mapping:

| Registry | Sony name | fast-init offset |
|---:|---|---:|
| `0x1F` / 31 | `DMS_OUTPUT` | `+0x142` |
| `0x20` / 32 | `NMS_OUTPUT` | `+0x143` |
| `0x21` / 33 | `NMS_INPUT` | `+0x144` |
| `0x56` / 86 | `FORCE_UPG` | `+0x3E3` |
| `0x58` / 88 | `D_USB_CLI_FLAG` | `+0x3E5` |

Exact official `bdpprog` provides native `d_rw_registry` through Sony `rm_get`/`rm_set`, and service command:

```text
setreg_rw
Registry Read/Write
access class 5
```

Syntax:

```text
setreg_rw r <ITEM>
setreg_rw w <ITEM> <VALUE>
```

UART `Password:` is the `bdpprog` service CLI. Access-class-5 credential:

```text
bp2012somt80
```

## 13. Restoration policy

Because the canonical physical baseline now exists and is corroborated, the goal is to restore **understood original state**, not merely silence UART.

Still prohibited:

- whole 2 MiB restore;
- whole `0x420` blind restore;
- raw `/dev/mtdblock24` writes;
- copying official updater pseudo-fast-init image;
- guessed values;
- writing `FORCE_UPG=FF` merely because raw canonical storage was `FF` without first confirming native semantics/readback.

Intentional repair must go through Sony's native registry path, register by register, after the read-only gate and explicit operator authorization.

## 14. Immediate physical gate — READ ONLY

No persistent write is authorized yet.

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

Expected from the current raw physical dump:

```text
DMS_OUTPUT      = 0
NMS_OUTPUT      = 0
NMS_INPUT       = 0
D_USB_CLI_FLAG  = 255 / 0xFF
FORCE_UPG       = 0
```

Canonical raw pre-DeepSeek state:

```text
DMS_OUTPUT      = 1
NMS_OUTPUT      = 1
NMS_INPUT       = 1
D_USB_CLI_FLAG  = 0
FORCE_UPG       = 0xFF raw-storage baseline
```

After read-only confirmation, review the exact minimal/native restoration set — especially the semantic treatment of `FORCE_UPG` — then obtain explicit operator authorization before any `setreg_rw w`.

Acceptance after authorized repair requires simultaneously:

```text
original quiet UART behavior restored on true cold boot
no persistent "enable log" / "enable cli input" flood
r3 direct-root telnet remains functional
normal Sony UI/runtime behavior preserved
```

Only then mark the clean baseline accepted and resume FunctionStatus Gate A v5 -> native PARTY -> AirPlay.

## 15. Updater/version policy

Runtime/UI remains Sony M16.R.0257-derived. Updater metadata M16.R.0258 is the clean-root deployment version.

Reserve **M16.R.0259** for the next meaningful product feature deployment after baseline acceptance.
