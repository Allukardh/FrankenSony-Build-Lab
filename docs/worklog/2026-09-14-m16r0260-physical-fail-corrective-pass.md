# M16.R.0260 — physical fail of first artifact + corrected same-version replacement

**Date:** 2026-09-14  
**Status:** first 0260 artifact PHYSICAL FAIL; corrected 0260 OFFLINE PASS / physical acceptance pending  
**Accepted baseline:** M16.R.0259  
**Version decision:** do **not** bump; M16.R.0260 remains the CLI release. M16.R.0261 stays reserved for AirPlay.

## 1. Physical result of first 0260 artifact

Installed/tested package:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Observed serial sequence:

```text
Command>whoami
boot

Command>omni
Access right change successful!

Command>whoami
Invalid command

Command>omni
Invalid command
```

Conclusions:

```text
right5 command lookup for omni                PASS
omni handler execution                        PASS
right5 -> right0 access-right store           PASS
success text through selective usb_print      PASS
right0 lookup for class5 whoami/omni           FAIL
```

Therefore the first 0260 artifact is **PHYSICAL FAIL / SUPERSEDED / DO NOT USE**.

## 2. Root cause

The offline model treated `_search_tbl()` as having one decisive generic ACL block. Physical behavior forced a re-read of the surrounding parser path and exposed **two independent access-right filters**.

Failed 0260 state:

```text
early filter
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
status: STOCK

late filter
VA   0x00F7ECB8..0x00F7ECD7
file 0x00F76CB8..0x00F76CD7
status: right0-universal patch PRESENT
```

The early stock block still implemented the native exclusions for classes4/5/6. Since `whoami` and `omni` were intentionally reclassified to class5, they were rejected after `omni` had successfully changed the session to right0.

This explains the physical signature exactly:

```text
right5 / boot
  omni class5 -> allowed
  handler sets right0 -> success

right0 / FRANK_OMNI
  whoami class5 -> rejected by EARLY stock filter -> Invalid command
  omni class5   -> rejected by EARLY stock filter -> Invalid command
```

The prior independent audit's 8x8 check modeled only the late ACL semantics. That was a real audit-coverage defect. Its artifact remains useful historical evidence but is no longer release authority.

## 3. Corrective patch — same M16.R.0260

The correction adds the right0 exception to the early filter only.

Preimage:

```text
file 0x00F76A08
02 00 53 E1  3A 00 00 3A
04 00 53 E3  38 00 00 0A
05 00 53 E3  36 00 00 0A
06 00 53 E3  34 00 00 0A
```

Corrected bytes:

```text
00 00 52 E3  05 00 00 0A
02 00 53 E1  38 00 00 3A
04 00 53 E3  01 00 00 3A
06 00 53 E3  34 00 00 9A
```

Conceptual semantics now match the late block:

```text
if current_right == 0:
    PASS
else:
    preserve native Sony hierarchy/silos
```

## 4. Corrected 0260 identities

Corrected `bdpprog`:

```text
size    25946932
SHA256  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
```

Corrected rootfs:

```text
size    77791232
SHA256  5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
```

Corrected `4.bin`:

```text
size    80972848
SHA256  bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
inner XOR-u32 0x50559fcd
```

Corrected same-version updater:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Updater members:

```text
8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  UPDATE/MSB16-FW.BIN     82810144
2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  UPDATE/MSB16-FW.ID      160
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN  26424128
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID   160
main XOR-u64 0xe933d723a7e10b7f
MB XOR-u64   0xfbe68d5997ae0de3
```

All decoded BIN/ID versions remain exactly `M16.R.0260`.

## 5. Strong differential proof

Compared directly with the physically tested failed 0260 `bdpprog`:

```text
ONLY file 0x00F76A08..0x00F76A27 differs
ONLY 32 bytes
```

The following are byte-identical between failed and corrected 0260:

```text
selective usb_print function
next function after usb_print
omni handler toggle
right5 enable patch
right5 immediate elevation patch
late ACL block
whoami/omni command records and class5 reclassification
FRANK_OMNI/omni strings
0259 direct CLI-TX patch
root telnet payload
kernel
```

At updater-envelope level, because both artifacts are M16.R.0260:

```text
MB BIN/ID pair: byte-identical
main BIN: only corrected embedded 4.bin differs
main ID: only resulting checksum differs
version fields: unchanged
```

## 6. Corrective clean-room gate

The corrected candidate was regenerated from the accepted 0259 source chain, not merely patched in-place from the failed firmware.

```text
corrected bdpprog from accepted 0259                     PASS
rootfs A == B byte-for-byte                              PASS
4.bin A == B byte-for-byte                               PASS
package A == B byte-for-byte                             PASS
canonical repo pipeline reproduces release byte-for-byte PASS
```

Independent corrective audit:

```text
[PASS] accepted 0259 + physical-fail 0260 identities exact
[PASS] corrected 0260 clean-room package A == B byte-for-byte
[PASS] ZIP members/order/hashes exact
[PASS] Sony BIN/ID remains M16.R.0260; size/XOR exact
[PASS] same-version 0260 replacement envelope confined to corrected main payload/checksum
[PASS] PIT/BIT metadata frozen
[PASS] kernel BIT14 byte-identical to accepted 0259
[PASS] rootfs semantic diff only bdpprog; all embedded identities exact
[PASS] corrected 0260 vs physical-fail 0260 differs only missing early ACL block
[PASS] 0259 -> corrected 0260 bdpprog diff confined to approved footprints
[PASS] both early and late right0-universal ACL blocks exact
[PASS] ACL truth table 8x8 verified for BOTH search paths; only right0 gains classes4/5/6
[PASS] OMNI immediate elevate/downgrade + whoami/omni class5 exact
[PASS] 0259 root/telnet/direct CLI-TX preserved
[PASS] selective usb_print + next function unchanged from tested 0260
[PASS] ALL M16.R.0260 CORRECTIVE INDEPENDENT OFFLINE AUDIT CHECKS
```

## 7. Physical acceptance sequence for corrected 0260

Do not combine this with PARTY/PCM.

```text
1. install exact corrected package SHA256 a1f7747b...33fb
2. normal boot -> no global UART flood
3. verify root telnet
4. Ctrl+C
5. Password: bp2012somt80
6. whoami -> boot
7. omni -> Access right change successful!
8. whoami -> FRANK_OMNI
9. omni -> immediate downgrade
10. whoami -> boot
11. optional log_stop / diagnostic read / log_stop_fn
```

Only after this physical sequence passes may M16.R.0260 become the accepted physical baseline and Gate B resume.

## 8. Version policy

```text
M16.R.0259 -> accepted reset-proof physical baseline
M16.R.0260 -> CLI/FRANK_OMNI release; corrected in-place until physical PASS
M16.R.0261 -> reserved for AirPlay integration after 0260 acceptance
```
