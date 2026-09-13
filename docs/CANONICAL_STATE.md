# Frank — canonical current state

**Canonical scope:** current ChatGPT-led FrankenSony engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical firmware:** clean M16.R.0258 **r3**, Sony M16.R.0257-derived runtime.  
**Direct-root telnet TCP/23:** **PHYSICAL PASS**.  
**Quiet/original-like UART:** **PHYSICAL PASS** after Sony-native `NMS_OUTPUT=1`.  
**Sony service CLI RX/password:** **PHYSICAL PASS** with `NMS_INPUT=0`.  
**Quiet UART + visible service CLI direct TX:** **PHYSICAL PASS in RAM**.  
**Next firmware:** M16.R.0259 clean-root + persistent direct Sony CLI TX, **OFFLINE PASS / PHYSICAL PENDING**.  
**Product goal after 0259 acceptance:** AirPlay Classic through native Sony PARTY path, only on user-selected AUDIO.

> **Restart point:** read this file, then `docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md`. Do not resurrect raw MTD repair, r4 `aw2s_*` suppression, IFCON key-debug, `upg_status`, Force-UPG as the global UART cause, package-zero-as-default reasoning, or the old conclusion that `NMS_OUTPUT=1` kills CLI RX.

## 1. Current physical Frank

Installed and physically accepted base:

```text
M16.R.0258 r3 updater
Sony M16.R.0257-derived runtime/files
persistent direct-root telnet
```

r3 root design:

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

UPDATA_M16R0258_CLEAN_ROOT_R3.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

## 2. Global UART cause — proved

Exact official M16.R.0257 U-Boot normal-boot logic:

```text
flags = 0
if fast_init_param[0x143] == 1: flags |= 1
if fast_init_param[0x144] == 1: flags |= 2
write flags -> physical 0x700080e8
```

Kernel consumes the same word through VA:

```text
0xfd0080e8
```

Semantics:

```text
bit 0 = 1 -> disable global log output
bit 0 = 0 -> enable global log output

bit 1 = 1 -> disable CLI input
bit 1 = 0 -> enable CLI input
```

Sony registry names:

```text
DMS_OUTPUT +0x142
NMS_OUTPUT +0x143
NMS_INPUT  +0x144
```

Historical original physical Frank:

```text
DMS_OUTPUT = 1
NMS_OUTPUT = 1
NMS_INPUT  = 1
```

DeepSeek-altered state before repair:

```text
DMS_OUTPUT = 0
NMS_OUTPUT = 0
NMS_INPUT  = 0
```

This caused:

```text
enable log
enable cli input
kernel/module startup flood
bdpprog/playback/ACFG/UI traces
aw2s_* events while using the Frank
Ctrl+C service path exposed
```

## 3. Current project-enhanced persistent register contract

The project does **not** restore all three bytes to original Sony `1/1/1`, because that would deliberately remove service CLI input.

Current physically proved state:

```text
DMS_OUTPUT = 0   left untouched; irrelevant to normal-boot gate used here
NMS_OUTPUT = 1   global/log output disabled
NMS_INPUT  = 0   serial service-CLI input enabled
```

Expected U-Boot/kernel word:

```text
flags = 0x01
```

Physical cold-boot result:

```text
preloader / ARM2 / early U-Boot output
normal boot mode
write dram: SBDV
then quiet
```

Operating menus, source, volume and normal functions no longer emits the former global UART avalanche.

Direct-root telnet remains PASS.

Other persistent fields are **not part of this solution** and remain untouched unless future evidence gives a separate reason:

```text
D_DIAG_MODE
FORCE_UPG
D_USB_CLI_FLAG
+0x3E2 and other managed fast-init fields
```

## 4. Sony-native registry route

Exact official mapping includes:

| Registry | Sony name | fast-init offset |
|---:|---|---:|
| 31 / `0x1F` | `DMS_OUTPUT` | `+0x142` |
| 32 / `0x20` | `NMS_OUTPUT` | `+0x143` |
| 33 / `0x21` | `NMS_INPUT` | `+0x144` |
| 86 / `0x56` | `FORCE_UPG` | `+0x3E3` |
| 88 / `0x58` | `D_USB_CLI_FLAG` | `+0x3E5` |

Official service command:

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

UART service credential:

```text
bp2012somt80
```

The physically executed `NMS_OUTPUT 0 -> 1` write used this native Sony path. It read the managed 0x420 record and wrote both mirrored copies at offsets `0x0` and `0x100000`; no raw MTD write was used.

## 5. Critical correction: `NMS_OUTPUT=1` does NOT kill CLI RX

The first post-repair observation was misleading: `Ctrl+C` produced no visible `Password:` and a blind command test failed, so the CLI was provisionally classified unavailable.

Fresh reverse plus physical RAM probes disproved that conclusion.

Exact `bdpprog` state:

```text
e_cli_enabled       @ 0x01B86FAC
_fgUserEnableInput  @ 0x01B86FB8
cli polling/direct  @ 0x019E2F04
```

State machine:

```text
2 = waiting for Ctrl+C
Ctrl+C -> 1
1 = password stage
correct bp2012somt80 -> 0
0 = CLI authenticated
```

Physical ptrace probe after the silent Ctrl+C:

```text
e_cli_enabled       = 1
_fgUserEnableInput  = 1
polling_print       = 0
```

After entering only the password:

```text
e_cli_enabled       = 0
_fgUserEnableInput  = 1
polling_print       = 0
```

Therefore:

```text
NMS_OUTPUT=1 suppresses the normal/common UART TX path
NMS_INPUT=0 keeps CLI RX alive
```

The service CLI was alive but its text output was hidden.

## 6. Direct Sony CLI TX — physical PASS

`bdpprog` already contains a separate CLI output path:

```text
cli_boot_print_str()
  polling=0 -> common TX path
  polling=1 -> SerPrintStr() -> /dev/drv_uart2
```

Built-in `log_stop` proved that this route works physically, but it also enables a separate diagnostic-direct mode and therefore exposed limited `lirc` timeout / CEC diagnostics.

The decisive experiment was:

```text
1. log_stop_fn -> UART silent again
2. set ONLY cli polling/direct flag in bdpprog RAM
3. press Enter
4. Command> reappears
5. setreg_rw r NMS_OUTPUT -> visible response
6. operate Frank extensively -> no global/menu avalanche
```

Physical classification:

```text
quiet normal operation             PASS
CLI RX                             PASS
Ctrl+C state transition            PASS
password authentication            PASS
CLI direct TX                      PASS
Command>                           PASS
service-command response           PASS
root telnet                        PASS
```

This is the desired two-access architecture.

Detailed evidence and helper caveat:

```text
docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md
```

## 7. Minimal persistent CLI patch

Exact r3 function:

```text
cli_boot_print_str @ VA 0x00F668F8
```

Relevant branch:

```asm
0x00F66904  ldrb r3,[...polling...]
0x00F66908  cmp  r3,#0
0x00F6690C  beq  common_TX
0x00F66910  pop  {r4,r5,r6,lr}
0x00F66914  b    SerPrintStr
```

File offset:

```text
0x00F5E90C
```

Production replacement:

```text
01 00 00 0A    ARM BEQ
        ->
00 00 A0 E1    ARM NOP / mov r0,r0
```

Effect:

```text
cli_boot_print_str always uses SerPrintStr -> /dev/drv_uart2
```

This does **not** enable global diagnostic-direct printing and does **not** re-enable the global log flood.

Exactly one ARM instruction changes; three byte values differ.

## 8. M16.R.0259 candidate — OFFLINE PASS

Version policy now becomes:

```text
M16.R.0258 = clean root baseline / r3
M16.R.0259 = clean root + persistent quiet service CLI
M16.R.0260 = expected AirPlay product integration, after 0259 physical acceptance
```

0259 is built directly from the canonical physical-pass 0258 r3 package.

Intentional new rootfs delta relative to r3:

```text
regular file /usr/local/bin/bdpprog differs
```

No other filesystem semantic delta exists.

### 0259 `bdpprog`

```text
MD5    362dd6cac3be66fbc9d06616576a7846
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
```

Preserved:

```text
/bin/franktel SHA256 a1215a45a32618c3adfb3806d1e5f7160bcf40453f908ab215b0a3247b89e754
bdpdrv.ko     SHA256 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
```

0259 rootfs:

```text
size   77,791,232
SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
```

0259 MediaTek `4.bin`:

```text
size   80,972,848
SHA256 db9ccdae3c0678a6e2f9ed0468b286bcc1e23de5f7b43754abd7874d681ba343
inner XOR-u32 0x5E38D891
rootfs id 17 @ 0x002C9950
```

Final updater members:

```text
cc3295944f9b32828c652ed6fcddc0fced12bf27612a0ac5eaab890831d07526  UPDATE/MSB16-FW.BIN     82,810,144
7290c4e3703f08eb564feb763ee0ca363827f75469f699a87ceb3c1f86e85bf5  UPDATE/MSB16-FW.ID             160
d6ae25e65e689d41ef438dcf94547d6bd20fcca7fae458f1a763d7504d2c82ce  UPDATE/MSB16-FW_MB.BIN  26,424,128
9962d5beb595c92a9b76ba722e6e4a552eea027646b2841154f370f83e947053  UPDATE/MSB16-FW_MB.ID          160
```

Checksums:

```text
main XOR-u64 0xD4D3CE715116BADA
MB   XOR-u64 0xFBE68D5997AE2DB5
```

Candidate ZIP:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,057
SHA256  804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
MD5     b99a06a89e06d20dbec7832c1c2f87cc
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

Classification:

```text
M16.R.0259 build/audit = OFFLINE PASS
M16.R.0259 physical    = PENDING OPERATOR FLASH/ACCEPTANCE
```

## 9. Factory Init / reset rule

A true Sony Factory Init can leave fast-init bytes at `FF`. U-Boot tests `byte == 1`, so `FF` behaves like `0` for these gates.

Therefore 0259 intentionally does **not** auto-write Sony persistent configuration on boot. The firmware patch makes the CLI TX persistent, but the complete quiet-CLI product state still requires the project registry contract:

```text
NMS_OUTPUT = 1
NMS_INPUT  = 0
```

After any true Factory Init, read these two values. If Factory Init changed them, restore them only through Sony's native CLI:

```text
setreg_rw w NMS_OUTPUT 1
setreg_rw w NMS_INPUT 0
```

then read back and cold boot.

A normal firmware update, normal reboot or AC cold boot is not a Factory Init.

## 10. 0259 physical acceptance gate

After operator-authorized installation:

```text
1. capture full normal boot UART
2. global Linux/userspace/menu flood must remain absent
3. TCP/23 -> direct root #
4. running bdpprog MD5 must be 362dd6cac3be66fbc9d06616576a7846
5. Ctrl+C once after settled boot
6. Password: must be visible
7. enter bp2012somt80
8. Command> must be visible
9. setreg_rw r NMS_OUTPUT -> visible response
10. operate menus/source/volume -> no former flood
11. true AC cold boot
12. repeat quiet + telnet + CLI checks
```

Only after this gate passes does M16.R.0259 become the canonical production baseline for Gate A v5 / PARTY / AirPlay.

## 11. Permanent closed/rejected branches

Do not return to these without contradictory new evidence:

```text
raw /dev/mtdblock24 repair
whole fast_init restore
whole 0x420 restore
package zeros as physical defaults
upg_status/dis_log as global UART repair
IFCON b_s_key_debug as flood cause
Power Mode alone
Force-UPG alone
r4 two-NOP aw2s_* symptom suppression
DMS_OUTPUT write merely to resemble original
D_DIAG_MODE restore merely to match old dump
D_USB_CLI_FLAG restore merely to match old dump
FORCE_UPG=FF write merely because raw historical byte was FF
```

## 12. Backup provenance — permanent

Canonical physical pre-DeepSeek backup:

```text
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/

fast_init_param.bin
Drive ID  1Y0q6hbOnNx5rSw-zFnqWfw8fXJtViR1f
MD5       34c16c88f773ff911783aa0bb8e72c0f
SHA256    e4f4c0332ee8d0bfd54e1ae5cd365131681f0429af086f9c3d60a6336ac6c53e
```

Old pendrive copy remains rejected as a complete backup but accepted as byte-level corroboration in its intact regions.

Historical raw current-state dump `45b87...` predates the later native `NMS_OUTPUT=1` write and must not be described as the exact current partition image.

## 13. AirPlay state after 0259

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS and native 44.1 kHz is solved.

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

AirPlay must be audible only when the user manually selects AUDIO; no automatic source switching.

Gate A v5 remains held only until the M16.R.0259 physical acceptance gate completes.
