# Frank — canonical current state

**Canonical scope:** current ChatGPT-led FrankenSony engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical firmware:** clean M16.R.0258 **r3**, Sony M16.R.0257-derived runtime.  
**Direct-root telnet TCP/23:** **PHYSICAL PASS**.  
**Quiet/original-like UART:** **PHYSICAL PASS** with current native `NMS_OUTPUT=1`.  
**Sony service CLI RX/password:** **PHYSICAL PASS** with current `NMS_INPUT=0`.  
**Quiet UART + visible service CLI direct TX:** **PHYSICAL PASS in RAM**.  
**Next firmware:** final reset-proof M16.R.0259 candidate, **OFFLINE BUILD/AUDIT PASS / PHYSICAL PENDING**.  
**Product goal after 0259 acceptance:** AirPlay Classic through native Sony PARTY path, only on user-selected AUDIO.

> **Restart point:** read this file, then `docs/worklog/2026-09-13-factory-reset-proof-uart-cli-pivot.md`, then `docs/worklog/2026-09-13-quiet-uart-persistent-service-cli-physical-pass.md` only for the detailed runtime proof. The earlier CLI-TX-only 0259 ZIP (`SHA256 804886a0...`) is superseded and must not be flashed.

## 1. Current physical Frank

Installed base:

```text
M16.R.0258 r3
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

Canonical r3 package:

```text
UPDATA_M16R0258_CLEAN_ROOT_R3.zip
size   107,023,773
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
```

r3 identities:

```text
bdpprog
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b
MD5    ef89fe9653bb4f509a9d320c3ac53a00

rootfs
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b

4.bin
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
inner XOR-u32 0x0D9F8D55
```

## 2. Global UART cause — proved

Exact official U-Boot normal-boot logic:

```text
flags = 0
if fast_init_param[0x143] == 1: flags |= 1
if fast_init_param[0x144] == 1: flags |= 2
write flags -> physical 0x700080e8
```

Kernel consumes this through VA `0xfd0080e8`:

```text
bit0 = 1 -> disable global log output
bit0 = 0 -> enable global log output

bit1 = 1 -> disable CLI input
bit1 = 0 -> enable CLI input
```

Sony registry names:

```text
DMS_OUTPUT +0x142
NMS_OUTPUT +0x143
NMS_INPUT  +0x144
```

Historical original Frank:

```text
DMS_OUTPUT=1
NMS_OUTPUT=1
NMS_INPUT=1
```

DeepSeek-altered state before repair:

```text
DMS_OUTPUT=0
NMS_OUTPUT=0
NMS_INPUT=0
```

That produced `enable log`, `enable cli input`, kernel/userspace/playback/ACFG/UI/aw2s flood and exposed the service input path.

## 3. Current physical enhanced state

The project deliberately does not restore original Sony `1/1/1`, because original `NMS_INPUT=1` disables service CLI input.

Current physically proved state:

```text
DMS_OUTPUT = 0   untouched; not required for normal-boot gate
NMS_OUTPUT = 1   global/log output disabled
NMS_INPUT  = 0   serial service-CLI input enabled
```

Physical cold boot:

```text
preloader / ARM2 / early U-Boot
normal boot mode
write dram: SBDV
then quiet
```

Menu/source/volume operation produces no former global flood. Telnet root remains PASS.

## 4. Service CLI — physical proof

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
0 = authenticated CLI
```

Read-only RAM probe physically proved, with global TX suppressed:

```text
after Ctrl+C:
  e_cli_enabled       = 1
  _fgUserEnableInput  = 1
  polling_print       = 0

after password bp2012somt80:
  e_cli_enabled       = 0
  _fgUserEnableInput  = 1
  polling_print       = 0
```

Therefore `NMS_OUTPUT=1` hides the common TX path but does not kill CLI RX.

`bdpprog` contains a separate TX path:

```text
cli_boot_print_str()
  polling=0 -> common/suppressed TX
  polling=1 -> SerPrintStr() -> /dev/drv_uart2
```

RAM-only physical separation test proved:

```text
CLI direct TX only             PASS
Command> visible               PASS
setreg_rw response visible     PASS
normal menu flood absent       PASS
```

## 5. Persistent `bdpprog` CLI-TX patch

Exact r3 function:

```text
cli_boot_print_str @ VA 0x00F668F8
file offset 0x00F5E90C
```

Patch:

```text
01 00 00 0A    ARM BEQ common_TX
        ->
00 00 A0 E1    ARM NOP / MOV r0,r0
```

Effect:

```text
cli_boot_print_str always uses SerPrintStr -> /dev/drv_uart2
```

This does not enable global diagnostic-direct printing.

Final 0259 `bdpprog`:

```text
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5    362dd6cac3be66fbc9d06616576a7846
```

## 6. Why the first 0259 candidate was insufficient

A true Sony Factory Init can leave the fast-init gate bytes at `FF`.

U-Boot tests exact equality to `1`, not nonzero:

```text
01 -> bit set
00 -> bit clear
FF -> also bit clear
```

Thus DeepSeek's bad *behavior* could survive Factory Init even if her exact `00` bytes became `FF`.

Likewise, a one-time raw NAND write of our desired `NMS_OUTPUT=1 / NMS_INPUT=0` would not be reset-proof because Factory Init can later overwrite those bytes.

The first 0259 candidate only made CLI TX firmware-persistent and therefore remained dependent on mutable fast-init values. It is superseded:

```text
OLD / DO NOT FLASH
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

## 7. Reset-proof kernel policy

Instead of writing NAND, 0259 forces the **same effective kernel state already physically proved** regardless of U-Boot's two persistent flag bits.

Exact decompressed kernel link base:

```text
0xC0008000
```

### Force global log disabled

At VA `0xC0008734`:

```text
01 20 13 E2    ANDS r2,r3,#1
        ->
01 20 B0 E3    MOVS r2,#1
```

The existing code stores `1` and selects the existing disable-log branch when the test is NE. `MOVS r2,#1` forces that same branch/state.

### Force service CLI input enabled

At VA `0xC000875C`:

```text
02 00 13 E3    TST r3,#2
        ->
00 00 13 E3    TST r3,#0
```

The existing EQ branch stores `1` in the CLI-input enable state. `TST r3,#0` always sets EQ and forces that existing path.

Result, independent of Factory Init fast-init contents:

```text
global UART log OFF
service CLI RX ON
```

U-Boot and fast-init storage themselves remain untouched.

## 8. Reset-proof kernel repack

Kernel is BIT payload ID 14, legacy uImage containing ARM zImage.

Base kernel uImage:

```text
SHA256 b059b3abf1a869552e3a66ec892395a9d4dbe971d57aab067503eef856b95b59
```

The gzip member starts at uImage-data offset `0x43D5`.

```text
original gzip member  2,256,275 bytes
new gzip member       2,255,103 bytes
slack/pad                 1,172 bytes
```

The shorter new member is zero-padded up to the original fixed `piggy_data_end`; the following 60-byte zImage linker tail remains byte-for-byte unchanged. uImage payload size/load/entry remain unchanged; header/data CRC are recomputed.

Final kernel:

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
HCRC   0xC85FE886
DCRC   0xAA07391E
```

Independent decompression proves the only semantic kernel changes are the two intended instructions.

## 9. Final M16.R.0259 reset-proof candidate — OFFLINE PASS

Version policy:

```text
M16.R.0258 = clean root baseline / r3
M16.R.0259 = root + reset-proof quiet UART + persistent Sony CLI
M16.R.0260 = expected AirPlay integration after 0259 physical acceptance
```

Rootfs:

```text
size   77,791,232
SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
semantic diff vs r3: only /usr/local/bin/bdpprog
```

Reset-proof `4.bin`:

```text
size   80,972,848
SHA256 50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
inner XOR-u32 0xEA71A1B1
```

PIT/BIT offsets/sizes are unchanged; only payload IDs change:

```text
14 kernel
17 rootfs
```

Updater members:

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

Canonical delivery ZIP — this is the **only 0259 candidate to flash**:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

A second clean-room build reproduced the ZIP byte-for-byte.

Independent offline audit:

```text
main BIN/ID version/size/XOR                      PASS
MB BIN/ID version/size/XOR                        PASS
4.bin size/PIT/BIT layout                         PASS
only BIT payload IDs 14+17 changed                PASS
4.bin inner XOR-u32                               PASS
rootfs semantic diff only bdpprog                 PASS
bdpprog direct CLI TX opcode                      PASS
kernel uImage HCRC/DCRC                           PASS
kernel gzip decompression                         PASS
fixed zImage input window/linker tail             PASS
decompressed kernel delta only two instructions   PASS
clean-room byte-for-byte rebuild                  PASS
```

Classification:

```text
0259 offline build/audit        PASS
0259 normal physical boot       PENDING
0259 AC cold-boot acceptance    PENDING
0259 Factory Init acceptance    PENDING
```

## 10. Physical acceptance gate

After normal Sony update:

```text
1. normal boot -> no global flood
2. TCP/23 -> direct root #
3. md5 /usr/local/bin/bdpprog -> 362dd6cac3be66fbc9d06616576a7846
4. Ctrl+C once -> visible Password:
5. enter bp2012somt80 -> visible Command>
6. service command output visible
7. menu/source/volume -> no global flood
8. true AC cold boot -> repeat
```

Then decisive Factory Init gate:

```text
9. true Sony Factory Init / restore defaults
10. allow reset/reboot normally
11. restore network connectivity only if reset cleared network settings
12. DO NOT write NMS_OUTPUT/NMS_INPUT
13. normal operation must stay quiet
14. telnet root must work once network is available
15. Ctrl+C -> visible Password:
16. bp2012somt80 -> visible Command>
17. read NMS_OUTPUT/NMS_INPUT only to record what reset left
18. menu/source/volume -> no global flood
19. final AC cold boot -> repeat quiet + telnet + CLI
```

Final acceptance requires simultaneously **after Factory Init + AC boot**:

```text
TELNET ROOT
+
CTRL+C / PASSWORD / COMMAND>
+
NO GLOBAL UART FLOOD
```

If any phase fails, preserve full UART capture and do not repair fast-init before analysis.

## 11. Sony-native registry route remains available

Service command:

```text
setreg_rw
Registry Read/Write
access class 5
password bp2012somt80
```

The earlier physical `NMS_OUTPUT 0 -> 1` write used Sony's native managed-record path and mirrored both 0x420 records correctly. This remains useful for diagnosis, but the final 0259 UART/CLI behavior no longer requires those values to survive Factory Init.

Other persistent fields remain outside this solution unless independently justified:

```text
DMS_OUTPUT
D_DIAG_MODE
FORCE_UPG
D_USB_CLI_FLAG
+0x3E2 and other managed fast-init fields
```

## 12. Permanent rejected/closed branches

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
FORCE_UPG=FF write merely because historical raw byte was FF
old 0259 candidate SHA256 804886a0...
```

## 13. Backup provenance

Canonical pre-DeepSeek physical backup remains indexed under:

```text
Frank AI Bridge/02_REFERENCE/DEVICE_BACKUPS/
NAND_BACKUP_2026-08-31_DO_NOT_MODIFY/
```

The auxiliary old pendrive copy remains rejected as a complete backup but accepted as corroboration in intact regions. Historical raw dumps predating the native `NMS_OUTPUT=1` write must not be described as exact current partition contents.

## 14. AirPlay after 0259

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS and native 44.1 kHz is solved.

Target:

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

Gate A v5 remains held only until final M16.R.0259 physical normal/cold/Factory-Init acceptance completes.
