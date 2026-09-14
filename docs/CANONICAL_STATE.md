# Frank — canonical current state

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Installed physical firmware:** **M16.R.0259 reset-proof baseline — PHYSICAL PASS**  
**M16.R.0260 final artifact:** **OFFLINE BUILD PASS / CLEAN-ROOM PASS / INDEPENDENT AUDIT PASS**  
**Active gate:** **M16.R.0260 physical acceptance**  
**Gate A v5:** **PHYSICAL PASS / CLOSED**  
**Gate B:** **INTENTIONALLY PAUSED until 0260 physical acceptance**  
**Gate C:** **BLOCKED**

> Restart from `docs/worklog/2026-09-14-m16r0260-final-offline-pass.md`. Do not reopen 0259, fast-init repair, UART recovery, old XIF emulation, process-memory observation or dynamic OMNI password work unless contradictory physical evidence appears.

## 1. Accepted physical baseline — M16.R.0259

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Accepted properties:

```text
persistent direct-root telnet TCP/23        PASS
quiet global UART                           PASS
Sony service CLI Ctrl+C/password/Command>   PASS
true AC cold boot                           PASS
true Sony Factory Init survival             PASS
```

Accepted 0259 identities:

```text
bdpprog SHA256 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
rootfs  SHA256 fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
4.bin   SHA256 50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
kernel  SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Persistent CLI-TX patch remains:

```text
bdpprog file 0x00F5E90C
01 00 00 0A -> 00 00 A0 E1
cli_boot_print_str -> SerPrintStr -> /dev/drv_uart2
```

Reset-proof kernel policy remains:

```text
VA 0xC0008734  ANDS r2,r3,#1 -> MOVS r2,#1   => global log forced OFF
VA 0xC000875C  TST  r3,#2   -> TST  r3,#0   => service CLI RX forced ON
```

## 2. M16.R.0260 FINAL artifact

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107,024,610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Final component identities:

```text
bdpprog size   25,946,932
bdpprog SHA256 967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c
bdpprog MD5    1fa9c88a494d0f7b4a306ed10ec7ae76

rootfs size    77,791,232
rootfs SHA256  d59996ea49323b9210e3b0429b140c19383839d2efcbba6373626cf65f9edbed

4.bin size     80,972,848
4.bin SHA256   cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85
inner XOR-u32  0x67a924b1
```

Updater members:

```text
1f3da9152baa4c5df1736f8c6ebd8531e2625290dc79cb1b6c959a07cb8b5f84  UPDATE/MSB16-FW.BIN    82810144
c6de0e942cb1ee5801cd915317b6d08e67e11541b9e2af0c24a14b5f41369d47  UPDATE/MSB16-FW.ID     160
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN 26424128
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID  160
main XOR-u64 0xa9c6daa39637dc12
MB XOR-u64   0xfbe68d5997ae0de3
```

Decoded versions in main BIN/ID and MB BIN/ID are all `M16.R.0260`.

## 3. Final CLI architecture

Normal state:

```text
Ctrl+C
Password: bp2012somt80
right5 / boot
```

Selective output:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0    -> original write(fd,buffer,len)
usb_print fd<0     -> SerPrintStr(buffer)
d_diag_printf      -> remains normally quiet
```

`usb_print` replacement stays within the original function footprint; original literals at VA `0x00F66524/0x00F66528` and next function at `0x00F6652C` remain untouched.

For diagnostic output that still uses `d_diag_printf`:

```text
log_stop
<command>
log_stop_fn
```

The former global UART flood remains disabled.

## 4. FRANK_OMNI final model

Native right names:

```text
0 supervisor
1 admin
2 guest
3 factory
4 diag
5 boot
6 cec
7 driver
```

Final operator model:

```text
right5 / boot --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

No second password, timestamp challenge or host calculator is used.

The final direct-elevation instruction is:

```text
handler VA        0x00F7DB74
bdpprog file off  0x00F75B74
old               F3 AD FF EB   ; BL x_cli_passwd(6)
final             00 00 A0 E3   ; MOV r0,#0
```

The existing Sony success path then executes `SUBS r4,r0,#0`, stores right0 and prints through `usb_print`. The right0 downgrade path remains unchanged.

Other 0260 patches remain the approved design:

```text
whoami class 7 -> 5
sumtk class 7 -> 5
"sumtk\0" -> "omni\0\0"
right5 rejection disabled in omni handler
right0 same-right case -> immediate right5 downgrade
right0 ACL -> command classes 0..7
"supervisor\0" -> "FRANK_OMNI\0"
```

ACL audit: only stock right0/class4, right0/class5 and right0/class6 change from false to true. Rights1..7 retain stock semantics except that the reclassified class5 `whoami`/`omni` are reachable in right5; under the patched matrix class5 is reachable only from right0 and right5.

FRANK_OMNI is RAM/session-only and is never the boot default.

## 5. Offline gate — CLOSED / PASS

```text
accepted 0259 package hash exact                      PASS
clean-room rootfs A/B byte-for-byte                  PASS
clean-room 4.bin A/B byte-for-byte                   PASS
clean-room package A/B byte-for-byte                 PASS
ZIP order/member hashes/stable metadata              PASS
Sony BIN/ID version, size, XOR-u64                   PASS
Sony envelope diff confinement                       PASS
PIT/BIT metadata frozen                              PASS
kernel BIT14 byte-identical to accepted 0259         PASS
inner 4.bin XOR                                      PASS
SquashFS semantic diff only /usr/local/bin/bdpprog   PASS
bdpdrv + franktel preserved                          PASS
0259 root/CLI direct-TX patches preserved            PASS
bdpprog diff confined to approved footprints         PASS
whoami/omni records exact                            PASS
right0->right5 toggle preserved                      PASS
right5 direct elevation/no x_cli_passwd(6)           PASS
ACL 8x8 truth table                                  PASS
usb_print live-path semantics                        PASS
final vs superseded 0260: only 4-byte OMNI call      PASS
independent offline audit                            PASS
```

Therefore the exact final package SHA256 `0550df45...5342` is **AUTHORIZED FOR PHYSICAL ACCEPTANCE TESTING**.

Superseded candidate:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
DO NOT FLASH
```

## 6. Required physical acceptance — next action

Use the established normal Sony updater path with the exact final package. Then perform only:

```text
1. normal boot; global UART flood remains absent
2. root telnet TCP/23 PASS
3. serial Ctrl+C
4. Password: bp2012somt80
5. whoami -> boot
6. omni -> immediate elevation; no second password/challenge
7. whoami -> FRANK_OMNI
8. omni -> immediate downgrade
9. whoami -> boot
10. optional log_stop -> diagnostic read -> log_stop_fn check
```

Do **not** run PARTY/PCM during this acceptance. First record 0260 physical acceptance, then resume Gate B in Chat 09.

Until that physical sequence passes, installed/canonical physical baseline remains 0259.

## 7. Gate A / AirPlay continuation

Gate A is closed:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

Accepted future audio target remains:

```text
AirPlay/Shairport PCM
 -> PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

After 0260 physical acceptance:

```text
Gate B -> resume PARTY lifecycle under AUDIO(9), zero PCM
Gate C -> first controlled native PCM
M16.R.0261 -> expected AirPlay integration package after Gate B/C
```
