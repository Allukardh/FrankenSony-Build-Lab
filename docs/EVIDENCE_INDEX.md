# Frank evidence index

Read `docs/CANONICAL_STATE.md` first. This file maps current conclusions to canonical artifacts/evidence.

## Current restart checkpoint

```text
docs/worklog/2026-09-14-m16r0260-physical-acceptance.md
```

Current state:

```text
accepted physical baseline: M16.R.0260 corrected replacement / PHYSICAL PASS
Gate A:                     PHYSICAL PASS / CLOSED
Gate B:                     READY / NEXT
Gate C:                     blocked until Gate B passes
M16.R.0261:                 reserved for AirPlay integration
```

## Accepted M16.R.0260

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

## Physical acceptance evidence

Accepted physical sequence:

```text
Command>omni
Access right change successful!
Command>whoami
FRANK_OMNI
Command>omni
Access right change successful!
Command>whoami
boot
```

Physical conclusions:

```text
right5 -> right0 immediate OMNI elevation      PASS
whoami under right0 -> FRANK_OMNI              PASS
right0 -> right5 immediate OMNI downgrade      PASS
whoami after downgrade -> boot                 PASS
```

Post-login settling evidence:

```text
immediate first whoami on one session -> one-time Invalid command
second whoami before any omni          -> boot
omni as first command after reboot     -> success
wait >5 s after Command>, first whoami -> boot
```

Conclusion: short post-authentication settling/timing quirk; no ACL/OMNI patch required.

Primary record:

```text
docs/worklog/2026-09-14-m16r0260-physical-acceptance.md
```

## Corrective history

First 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / SUPERSEDED / DO NOT USE
```

Failure evidence:

```text
whoami -> boot
omni   -> Access right change successful!
whoami -> Invalid command
omni   -> Invalid command
```

Root cause:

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

Accepted corrected 0260 added the same right0-universal exception to the early block. Relative to the physically failed 0260 `bdpprog`, only that 32-byte block changes.

Corrective offline audit:

```text
accepted 0259 + failed 0260 identities exact                     PASS
corrected 0260 package A == B byte-for-byte                      PASS
Sony BIN/ID remains M16.R.0260; size/XOR exact                  PASS
PIT/BIT metadata frozen                                          PASS
kernel byte-identical to accepted 0259                           PASS
rootfs semantic diff only /usr/local/bin/bdpprog                 PASS
corrected vs failed 0260 differs only early ACL 32-byte block    PASS
both early and late right0-universal ACL blocks exact            PASS
ACL 8x8 verified for BOTH search paths                           PASS
OMNI immediate elevate/downgrade exact                           PASS
selective usb_print unchanged                                    PASS
independent corrective audit                                     PASS
```

Reproducible scripts live in `patches/cli-omni/`.

Older superseded candidate:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
DO NOT USE
```

## Historical M16.R.0259 evidence

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

0259 established the accepted reset-proof foundation: root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival. Those properties are preserved by the accepted 0260 architecture.

## Gate A / AirPlay evidence

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 0x04
AUDIO = 0x09
```

Gate A is CLOSED/PASS. Gate B is now READY/NEXT. Accepted later audio target remains `PB_MEDIA_AUDIO_PARTY = 29`, LPCM S16 stereo, native sample-rate enum `1 = 44100`, upstream of the normal Sony SOUND EFFECT path.

M16.R.0261 remains reserved for AirPlay integration after Gate B/C.
