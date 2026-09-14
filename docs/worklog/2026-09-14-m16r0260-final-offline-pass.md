# M16.R.0260 FINAL — clean-room build + independent audit PASS

**Date:** 2026-09-14  
**Status:** **OFFLINE GATE CLOSED / PASS — AUTHORIZED FOR PHYSICAL ACCEPTANCE**  
**Installed physical baseline:** M16.R.0259 accepted  
**Gate A:** PHYSICAL PASS / CLOSED  
**Gate B:** intentionally paused until this package is physically accepted

## Decision that finalized 0260

The first audited 0260 candidate used:

```text
right5 -> omni -> x_cli_passwd(6) dynamic UTC challenge -> right0
```

That design was rejected for operational usability. The approved final model is:

```text
right5 / boot       --omni--> right0 / FRANK_OMNI immediately
right0 / FRANK_OMNI --omni--> right5 / boot immediately
```

The normal Sony login remains `bp2012somt80`. FRANK_OMNI remains an explicit RAM/session-only elevation; it is never the boot default.

## Minimal final binary change

The superseded candidate already had the correct right5 admission, right0 downgrade, ACL, command records/strings and selective `usb_print` path. The final change therefore required one ARM instruction only:

```text
omni handler VA       0x00F7DB74
bdpprog file offset   0x00F75B74

superseded: F3 AD FF EB   BL  x_cli_passwd(6)
final:      00 00 A0 E3   MOV r0,#0
```

Immediately after this location, the untouched Sony code executes:

```asm
SUBS r4,r0,#0
MOVNE r4,#0
BNE failure
... success ...
STR r4,[current_right]
```

Thus `MOV r0,#0` reuses the native success path and stores right0 without code cave, extra data or new control structure.

`right0 -> omni -> right5` remains the existing 0260 toggle path:

```asm
CMP   r4,#0
MOVEQ r4,#5
BEQ   success/store
```

## Retained 0260 changes

All other approved changes are unchanged:

```text
usb_print selective direct UART output
whoami class 7 -> 5
sumtk class 7 -> 5
sumtk string -> omni
right5 rejection disabled in omni handler
right0 same-right path -> right5 downgrade
right0 ACL -> command classes 0..7
supervisor string -> FRANK_OMNI
```

`d_diag_printf` remains normally quiet. `log_stop` / `log_stop_fn` remain the temporary diagnostic-output control.

## Accepted input

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107024600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Accepted 0259 `bdpprog`:

```text
size    25946932
SHA256  0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
```

## Final component identities

```text
bdpprog
size    25946932
SHA256  967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c
MD5     1fa9c88a494d0f7b4a306ed10ec7ae76

rootfs A/B
size    77791232
SHA256  d59996ea49323b9210e3b0429b140c19383839d2efcbba6373626cf65f9edbed
A == B  byte-for-byte PASS

4.bin A/B
size    80972848
SHA256  cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85
A == B  byte-for-byte PASS
inner XOR-u32 0x67a924b1
```

The rootfs remains at BIT17 offset `0x2c9950`, size `77791232`. Kernel BIT14 is byte-identical to accepted 0259:

```text
SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

## Final updater

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Members:

```text
1f3da9152baa4c5df1736f8c6ebd8531e2625290dc79cb1b6c959a07cb8b5f84  UPDATE/MSB16-FW.BIN     82810144
c6de0e942cb1ee5801cd915317b6d08e67e11541b9e2af0c24a14b5f41369d47  UPDATE/MSB16-FW.ID      160
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN  26424128
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID   160
```

```text
main XOR-u64 0xa9c6daa39637dc12
MB XOR-u64   0xfbe68d5997ae0de3
```

Main BIN/ID and MB BIN/ID all decode to `M16.R.0260`.

## Portable reproducibility proof

The repository-ready scripts were re-run after the final audit from only the accepted 0259 updater plus the exact squashfs-tools-ng 1.0.0 toolchain. The hardened scripts enforce both input and output hashes. Results:

```text
extract_0259_components.py -> accepted 4.bin/rootfs/bdpprog hashes exact PASS
build_bdpprog_0260.py      -> 967560d2...0373c byte-identical PASS
build_rootfs_0260.py       -> d59996ea...edbed byte-identical PASS
repack_4_0259_to_0260.py   -> cb360802...bfc85 byte-identical PASS
build_package_0260.py      -> 0550df45...5342 byte-identical PASS
```

The independent auditor was also made portable by using temporary directories rather than session-specific paths, then rerun with the same complete PASS result.

## Independent audit result

```text
[PASS] accepted 0259 input hash exact
[PASS] clean-room package rebuild A == B byte-for-byte
[PASS] ZIP member order, member hashes and stable metadata
[PASS] Sony BIN/ID version, size and XOR-u64 (main + MB)
[PASS] Sony envelope diff confined to version/checksum/new 4.bin
[PASS] PIT/BIT metadata frozen; only BIT17 payload + inner XOR changed
[PASS] kernel BIT14 byte-identical to accepted 0259
[PASS] inner 4.bin XOR valid
[PASS] SquashFS semantic diff only /usr/local/bin/bdpprog
[PASS] embedded candidate bdpprog exact; bdpdrv + franktel preserved
[PASS] accepted 0259 root-telnet and CLI direct-TX patches preserved
[PASS] bdpprog diff confined to approved 0260 footprints
[PASS] whoami + omni records: only class 7->5; handler/name pointers preserved
[PASS] omni handler: right0->right5 preserved; right5 skips x_cli_passwd(6) with MOV r0,#0
[PASS] ACL truth table 8x8: only right0 gains classes 4/5/6
[PASS] class5 whoami/omni reachable only in right0 and right5; reachable omni toggle is 5->0 and 0->5
[PASS] usb_print live path: fd>=0 strlen/write; fd<0 -> SerPrintStr; literals + next function preserved
[PASS] new final vs superseded 0260 candidate: only 4-byte x_cli_passwd(6) call changed
[PASS] ALL M16.R.0260 FINAL INDEPENDENT OFFLINE AUDIT CHECKS
```

The superseded candidate package:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
```

is **DO NOT FLASH**. Its extracted `bdpprog` differs from the final one only at `0x00F75B74..0x00F75B77`.

## Physical acceptance sequence

Use the exact final package above through the already established normal Sony update path. Then:

```text
1. boot normally; global UART flood remains absent
2. confirm root telnet TCP/23
3. serial Ctrl+C
4. enter bp2012somt80
5. whoami -> boot
6. omni -> immediate elevation, no timestamp challenge/password
7. whoami -> FRANK_OMNI
8. omni -> immediate downgrade
9. whoami -> boot
10. optional: log_stop -> diagnostic read -> log_stop_fn
```

Do not run PARTY/PCM during the same acceptance. Once 0260 is physically accepted, record that state first and then resume Gate B in Chat 09.
