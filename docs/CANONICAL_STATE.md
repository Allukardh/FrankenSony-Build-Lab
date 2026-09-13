# Frank — canonical current state

**Canonical scope:** current ChatGPT-led FrankenSony engineering process.  
**Device:** Sony BDV-E2100 “Frank”.  
**Installed physical firmware:** **M16.R.0259 reset-proof baseline**.  
**Direct-root telnet TCP/23:** **PHYSICAL PASS**.  
**Quiet global UART:** **PHYSICAL PASS**.  
**Sony service CLI via Ctrl+C/password/Command>:** **PHYSICAL PASS**.  
**True AC cold boot:** **PHYSICAL PASS**.  
**True Sony Factory Init survival:** **PHYSICAL PASS**.  
**Active project gate:** **AirPlay FunctionStatus Gate A v5**.

> **Restart point:** read this file, then `docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md`, then `docs/worklog/2026-09-12-gateA-runtime.md`. The UART/CLI baseline is CLOSED. Do not reopen raw MTD repair, fast-init restoration, r4 `aw2s_*` suppression, IFCON key-debug, `upg_status`, Force-UPG or the old conclusion that `NMS_OUTPUT=1` kills CLI RX unless contradictory new physical evidence appears.

## 1. Canonical physical baseline — M16.R.0259

Final accepted updater:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Physical acceptance on the real Frank:

```text
normal Sony update installation      PASS
normal boot                           PASS
true AC cold boot                     PASS
true Sony Factory Init                PASS
post-reset first boot                 PASS
post-reset final AC cold boot         PASS
quiet normal UART                     PASS
direct-root telnet                    PASS
Ctrl+C service CLI                    PASS
bp2012somt80 authentication           PASS
visible Command>                      PASS
visible service-command responses     PASS
former global menu/UI/kernel flood    ABSENT
manual NMS repair after reset         NOT REQUIRED
```

This is now the production foundation for all subsequent FrankenSony work.

## 2. Persistent root access

The accepted root hook remains:

```text
bdpprog command slot: /bin/franktel &
```

`/bin/franktel`:

```sh
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Physical result:

```text
TCP/23 -> direct root #
no username/password
```

## 3. Global UART cause — proved historical chain

Official U-Boot normal-boot logic reads:

```text
fast_init_param +0x143 = NMS_OUTPUT
fast_init_param +0x144 = NMS_INPUT
```

and constructs:

```text
flags = 0
if NMS_OUTPUT == 1: flags |= 1
if NMS_INPUT  == 1: flags |= 2
write flags -> physical 0x700080e8
```

The kernel consumes the same word through VA `0xfd0080e8`:

```text
bit0 = 1 -> disable global log output
bit0 = 0 -> enable global log output

bit1 = 1 -> disable CLI input
bit1 = 0 -> enable CLI input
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

That produced `enable log`, `enable cli input` and the kernel/userspace/playback/ACFG/UI/`aw2s_*` avalanche.

A later Sony-native write of `NMS_OUTPUT=1` physically proved the quiet-output behavior while `NMS_INPUT=0` retained CLI RX. That runtime proof became the behavioral reference for the final reset-proof firmware.

## 4. Sony service CLI — physical proof

Exact `bdpprog` userspace state discovered during the investigation:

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

Read-only RAM probes physically proved that `Ctrl+C` and the password still worked while normal TX was globally suppressed. The problem was only CLI TX visibility.

`bdpprog` already contained a separate TX route:

```text
cli_boot_print_str()
  -> SerPrintStr()
  -> /dev/drv_uart2
```

A RAM-only experiment physically proved that this route gives visible `Command>` and visible service-command responses without restoring the old global flood.

## 5. Persistent `bdpprog` CLI-TX patch

Canonical patch:

```text
cli_boot_print_str @ VA 0x00F668F8
file offset 0x00F5E90C

01 00 00 0A    ARM BEQ common_TX
        ->
00 00 A0 E1    ARM NOP / MOV r0,r0
```

Effect:

```text
cli_boot_print_str always uses SerPrintStr -> /dev/drv_uart2
```

This does not enable global diagnostic-direct printing.

Final `bdpprog`:

```text
SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
MD5    362dd6cac3be66fbc9d06616576a7846
```

## 6. Reset-proof kernel policy

A one-time NAND write could not satisfy the product requirement because a later Factory Init can overwrite the same fast-init fields. Therefore the final 0259 moves FrankenSony UART policy into the kernel's final flag decisions.

Decompressed kernel link base:

```text
0xC0008000
```

Force global log disabled:

```text
VA 0xC0008734
01 20 13 E2    ANDS r2,r3,#1
        ->
01 20 B0 E3    MOVS r2,#1
```

Force service CLI input enabled:

```text
VA 0xC000875C
02 00 13 E3    TST r3,#2
        ->
00 00 13 E3    TST r3,#0
```

Result regardless of Factory Init fast-init values:

```text
global/kernel/userspace UART flood OFF
Sony service-CLI RX ON
```

U-Boot and fast-init storage themselves are not patched or auto-written.

Final reset-proof kernel uImage:

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
HCRC   0xC85FE886
DCRC   0xAA07391E
```

## 7. Final 0259 build identities

Rootfs:

```text
size   77,791,232
SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
semantic delta vs 0258 r3: /usr/local/bin/bdpprog only
```

MediaTek `4.bin`:

```text
size   80,972,848
SHA256 50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
inner XOR-u32 0xEA71A1B1
```

Only BIT payload IDs 14 (kernel) and 17 (rootfs) change relative to r3; PIT/BIT offsets and sizes remain unchanged.

Main updater:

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

Offline audit and clean-room byte-for-byte rebuild: PASS.

## 8. Factory Init acceptance — decisive PASS

Historical Factory Init behavior can leave relevant fast-init fields at values such as `FF`. U-Boot tests exact equality to `1`, therefore `FF` behaves like a cleared bit for these gates.

The final M16.R.0259 was explicitly tested with a true Sony restore-to-factory-defaults. The operator followed the rule not to repair `NMS_OUTPUT` / `NMS_INPUT` after reset.

After reset, and again after a final AC cold boot:

```text
quiet UART                         PASS
direct-root telnet                PASS
Ctrl+C -> Password:               PASS
bp2012somt80 -> Command>          PASS
service-command output            PASS
normal Frank UI/menu operation    PASS
former global flood               ABSENT
```

Therefore the reset-proof architecture is **PHYSICALLY PROVED** and no longer depends on retained fast-init register values.

## 9. Superseded/rejected package and branches

The earlier CLI-TX-only 0259 candidate is permanently superseded:

```text
OLD / DO NOT FLASH
SHA256 804886a0008b2e0e0532ee4593fe6fcaaca425787f5420e1285ca65d22c9d582
```

Do not reopen without contradictory new evidence:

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
D_DIAG_MODE restore merely to match historical backup
D_USB_CLI_FLAG restore merely to match historical backup
FORCE_UPG=FF write merely because historical raw byte was FF
```

## 10. Sony-native registry route remains available

Official service command:

```text
setreg_rw
Registry Read/Write
access class 5
password bp2012somt80
```

Known mapping:

```text
DMS_OUTPUT    +0x142
NMS_OUTPUT    +0x143
NMS_INPUT     +0x144
FORCE_UPG     +0x3E3
D_USB_CLI_FLAG +0x3E5
```

This route remains useful for diagnosis and controlled Sony-native changes, but the accepted 0259 UART/CLI behavior does **not** require any particular `NMS_OUTPUT/NMS_INPUT` values after Factory Init.

## 11. Active AirPlay state

AirPlay Classic transport/Shairport Sync 5.5.1 is already runtime/physical PASS. Native 44.1 kHz is solved.

Accepted product target:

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

## 12. Active gate — FunctionStatus Gate A v5

Gate A v1-v4 are closed historical diagnostics. v4 physically proved that standalone `libX2.so` cannot safely recreate the initialized Sony host runtime; the first complex host boundary was `sRM_GetGlobalUniqueMsgGrpName`.

The architecture pivot identified a cleaner native `bdpprog` surface:

```text
info_function_of_syscon_get() @ 0x0057DF64
```

and the current FunctionStatus byte/fallback state inside the host.

**Gate A v5 is now UNBLOCKED and ACTIVE.** Its purpose is narrow and read-only:

```text
manually select TV
 -> observe FunctionStatus
 -> expected 4

manually select AUDIO
 -> observe FunctionStatus
 -> expected 9
```

No PARTY lifecycle, PCM injection, source switching or XIF emulation belongs in Gate A v5.

After Gate A v5 source semantics are physically closed, proceed to Gate B PARTY lifecycle/source isolation, then Gate C first native PCM.

## 13. Restart rule

For the next chat/session read, in order:

```text
README.md
docs/CANONICAL_STATE.md
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
docs/worklog/2026-09-12-gateA-runtime.md
```

Then resume **Gate A v5**. Do not spend the next session revalidating the 0259 baseline unless new physical evidence contradicts this acceptance.
