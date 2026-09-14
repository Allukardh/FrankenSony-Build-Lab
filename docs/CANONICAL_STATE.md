# Frank — canonical current state

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Accepted physical baseline:** M16.R.0259 — PHYSICAL PASS  
**Installed test firmware:** M16.R.0260 first artifact — PHYSICAL FAIL / SUPERSEDED  
**Corrected M16.R.0260 replacement:** OFFLINE BUILD PASS / CLEAN-ROOM PASS / INDEPENDENT AUDIT PASS  
**Active gate:** corrected M16.R.0260 physical acceptance  
**Gate A v5:** PHYSICAL PASS / CLOSED  
**Gate B:** INTENTIONALLY PAUSED until corrected 0260 acceptance  
**Gate C:** BLOCKED

> Restart from `docs/worklog/2026-09-14-m16r0260-physical-fail-corrective-pass.md`.

## 1. Accepted baseline — M16.R.0259

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107024600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f
```

Accepted properties remain unchanged:

```text
persistent direct-root telnet TCP/23        PASS
quiet global UART                           PASS
Sony service CLI Ctrl+C/password/Command>   PASS
true AC cold boot                           PASS
true Sony Factory Init survival             PASS
```

Canonical 0259 identities:

```text
bdpprog 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
rootfs  fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
4.bin   50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
kernel  1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

## 2. First M16.R.0260 artifact — PHYSICAL FAIL

Superseded package:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Physical evidence:

```text
whoami -> boot
omni   -> Access right change successful!
whoami -> Invalid command
omni   -> Invalid command
```

Interpretation: the right5 -> right0 change succeeded; command lookup failed after entering right0.

### Root cause

`_search_tbl()` has two separate access-right filters.

The first 0260 universalized only the later block:

```text
VA   0x00F7ECB8..0x00F7ECD7
file 0x00F76CB8..0x00F76CD7
```

The earlier block remained stock:

```text
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
```

That earlier stock block still rejected command classes 4/5/6 under right0. Because `whoami` and `omni` were deliberately reclassified to class5, both became `Invalid command` immediately after the successful elevation.

The previous offline auditor modeled only the later ACL path. That was a real audit coverage gap and is superseded.

## 3. Corrected M16.R.0260 replacement

**No version bump.** M16.R.0260 remains the CLI/FRANK_OMNI release until physical acceptance passes. M16.R.0261 remains reserved for AirPlay.

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Corrected components:

```text
bdpprog size    25946932
bdpprog SHA256  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs size     77791232
rootfs SHA256   5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin size      80972848
4.bin SHA256    bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel SHA256   1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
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

All decoded updater versions remain `M16.R.0260`.

## 4. Corrective delta

Relative to the physically tested failed 0260 `bdpprog`, the corrected `bdpprog` changes **only**:

```text
file 0x00F76A08..0x00F76A27
VA   0x00F7EA08..0x00F7EA27
size 32 bytes
```

The corrected early block is:

```text
00 00 52 E3  05 00 00 0A
02 00 53 E1  38 00 00 3A
04 00 53 E3  01 00 00 3A
06 00 53 E3  34 00 00 9A
```

It implements the same right0 exception already used by the late block:

```text
right0 / FRANK_OMNI -> classes 0..7
rights1..7          -> native Sony semantics
```

The late block at file `0x00F76CB8..0x00F76CD7` remains unchanged from the first 0260 artifact.

## 5. Intended 0260 CLI model — unchanged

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
d_diag_printf      -> normally quiet
```

Diagnostic output remains temporary:

```text
log_stop
<diagnostic command>
log_stop_fn
```

OMNI toggle remains:

```text
right5 / boot --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

No second password, no timestamp challenge, no host helper, no NAND/fast-init state. FRANK_OMNI is RAM/session-only.

## 6. Corrective offline gate — CLOSED / PASS

```text
accepted 0259 source identities exact                          PASS
corrected bdpprog clean-room from accepted 0259               PASS
rootfs A/B byte-for-byte                                      PASS
4.bin A/B byte-for-byte                                       PASS
package A/B byte-for-byte                                     PASS
Sony BIN/ID remains M16.R.0260; size/XOR exact               PASS
same-version replacement confined to main payload/checksum    PASS
PIT/BIT metadata frozen                                       PASS
kernel byte-identical to accepted 0259                        PASS
rootfs semantic diff only /usr/local/bin/bdpprog              PASS
corrected vs failed 0260 bdpprog: only early ACL 32 bytes     PASS
0259 -> corrected 0260 diff confined to approved footprints   PASS
both early + late ACL blocks exact                            PASS
ACL 8x8 checked for both search paths                         PASS
OMNI immediate elevation/downgrade exact                      PASS
0259 telnet/root/direct CLI-TX preserved                      PASS
selective usb_print unchanged from physically tested 0260     PASS
independent corrective audit                                  PASS
```

The exact corrected package SHA256 `a1f7747b...33fb` is authorized for the **next physical acceptance test**.

## 7. Superseded artifacts

```text
0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / SUPERSEDED / DO NOT USE

36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
OLDER SUPERSEDED CANDIDATE / DO NOT USE
```

## 8. Next physical acceptance

After installing the corrected 0260, test only:

```text
1. normal boot; UART remains quiet
2. root telnet PASS
3. Ctrl+C
4. bp2012somt80
5. whoami -> boot
6. omni -> Access right change successful!
7. whoami -> FRANK_OMNI
8. omni -> immediate downgrade
9. whoami -> boot
10. optional log_stop / diagnostic read / log_stop_fn
```

Do not run PARTY/PCM in this acceptance pass.

## 9. Version / AirPlay policy

```text
M16.R.0259 -> accepted reset-proof baseline
M16.R.0260 -> CLI/FRANK_OMNI; remains 0260 until physical PASS
M16.R.0261 -> reserved for AirPlay integration after 0260 physical acceptance
```

Gate A remains CLOSED/PASS. Gate B remains intentionally paused. Gate C remains blocked.
