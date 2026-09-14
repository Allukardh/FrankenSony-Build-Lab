# Frank evidence index

Read `docs/CANONICAL_STATE.md` first. This file maps current conclusions to canonical artifacts/evidence.

## Current restart checkpoint

```text
docs/worklog/2026-09-14-m16r0260-physical-fail-corrective-pass.md
```

Current state:

```text
accepted physical baseline: M16.R.0259 PASS
installed test firmware:    first M16.R.0260 artifact / PHYSICAL FAIL
corrected M16.R.0260:       offline corrective PASS
active gate:                corrected 0260 physical acceptance
Gate A:                     PHYSICAL PASS / CLOSED
Gate B:                     intentionally paused
Gate C:                     blocked
```

## Accepted M16.R.0259

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107024600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f

bdpprog 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
rootfs  fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
4.bin   50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
kernel  1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

## First M16.R.0260 — physical failure evidence

Superseded artifact:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

Physical transcript:

```text
whoami -> boot
omni   -> Access right change successful!
whoami -> Invalid command
omni   -> Invalid command
```

This proves elevation itself succeeded and command lookup failed after entering right0.

Root cause evidence:

```text
_search_tbl early ACL
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
status in failed 0260: STOCK

_search_tbl late ACL
VA   0x00F7ECB8..0x00F7ECD7
file 0x00F76CB8..0x00F76CD7
status in failed 0260: patched right0-universal
```

The earlier stock block rejected class5 `whoami`/`omni` under right0. The previous 8x8 audit covered only the later path and is superseded.

## Corrected M16.R.0260 — offline evidence

No version bump. Corrected package replaces the failed 0260:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Components:

```text
bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs  5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin   bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel  1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Updater members:

```text
8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  UPDATE/MSB16-FW.BIN
2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  UPDATE/MSB16-FW.ID
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID
```

Main XOR-u64 `0xe933d723a7e10b7f`; MB XOR-u64 `0xfbe68d5997ae0de3`. All decoded versions remain `M16.R.0260`.

Corrective delta vs physically tested failed 0260 `bdpprog`:

```text
ONLY file 0x00F76A08..0x00F76A27 changes
32 bytes
```

Corrected early block:

```text
00 00 52 E3  05 00 00 0A
02 00 53 E1  38 00 00 3A
04 00 53 E3  01 00 00 3A
06 00 53 E3  34 00 00 9A
```

The late block remains exactly the previously approved right0-universal patch.

## Corrective offline audit evidence

```text
accepted 0259 + failed 0260 identities exact                     PASS
corrected 0260 package A == B byte-for-byte                      PASS
ZIP members/order/hashes exact                                   PASS
Sony BIN/ID remains M16.R.0260; size/XOR exact                  PASS
same-version replacement envelope confined to main payload/ID    PASS
PIT/BIT metadata frozen                                          PASS
kernel byte-identical to accepted 0259                           PASS
rootfs semantic diff only /usr/local/bin/bdpprog                 PASS
corrected vs failed 0260 differs only early ACL 32-byte block    PASS
0259 -> corrected 0260 diff confined to approved footprints      PASS
both early and late right0-universal ACL blocks exact            PASS
ACL 8x8 verified for BOTH search paths                           PASS
OMNI immediate elevate/downgrade + whoami/omni class5 exact     PASS
0259 root/telnet/direct CLI-TX preserved                         PASS
selective usb_print + next function unchanged from tested 0260   PASS
independent corrective audit                                     PASS
```

Reproducible scripts and frozen result summary live in `patches/cli-omni/`.

## Superseded 0260 artifacts

```text
0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / DO NOT USE

36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
OLDER SUPERSEDED CANDIDATE / DO NOT USE
```

## Selective CLI output evidence

Corrected 0260 retains:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0 -> original write(fd,...)
usb_print fd<0  -> SerPrintStr(buffer)
d_diag_printf   -> normally quiet
```

`log_stop` / `log_stop_fn` remain temporary diagnostic-output controls.

## Gate A / AirPlay evidence

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 0x04
AUDIO = 0x09
```

Gate A remains CLOSED/PASS. M16.R.0261 remains reserved for AirPlay integration after corrected 0260 physical acceptance.
