# Frank evidence index

Read `docs/CANONICAL_STATE.md` first. This file maps current conclusions to canonical artifacts/evidence.

## Current restart checkpoint

```text
docs/worklog/2026-09-14-m16r0260-final-offline-pass.md
```

Current state:

```text
installed physical baseline: M16.R.0259 PASS
M16.R.0260 final: offline build/audit PASS
active gate: 0260 physical acceptance
Gate A: PHYSICAL PASS / CLOSED
Gate B: intentionally paused
Gate C: blocked
```

## Accepted M16.R.0259

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
size    107,024,600
SHA256  05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
MD5     497963adfac1c4645fc41dabe97c3a4f

bdpprog 0a94df8e0bb68fed95d816e39ce89b5b38b4dab2d0ff83a790f9f7ca446d0503
rootfs  fb5e35ade626f51cb1f3dfeabdd1cf8c642cf346ab26d1038e3295ea4745fb08
4.bin   50ce9d3113f3d8fe6761168dfb938e3e5d8c9f9cdec3b7f107f4bc42dd24fbe9
kernel  1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Primary physical records:

```text
docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md
docs/worklog/2026-09-14-gateA-v5-physical-pass.md
```

## M16.R.0260 FINAL — offline evidence

Final package:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107,024,610
SHA256  0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
MD5     4a7a0a9f16bc0bc4a96713ec617df774
```

Components:

```text
bdpprog SHA256 967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c
rootfs  SHA256 d59996ea49323b9210e3b0429b140c19383839d2efcbba6373626cf65f9edbed
4.bin   SHA256 cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85
```

Updater members:

```text
1f3da9152baa4c5df1736f8c6ebd8531e2625290dc79cb1b6c959a07cb8b5f84  UPDATE/MSB16-FW.BIN
c6de0e942cb1ee5801cd915317b6d08e67e11541b9e2af0c24a14b5f41369d47  UPDATE/MSB16-FW.ID
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID
```

Main XOR-u64 `0xa9c6daa39637dc12`; MB XOR-u64 `0xfbe68d5997ae0de3`. All decoded versions are `M16.R.0260`.

Offline gate evidence:

```text
accepted 0259 input hash exact                      PASS
rootfs A/B byte-for-byte                            PASS
4.bin A/B byte-for-byte                             PASS
package A/B byte-for-byte                           PASS
ZIP structure/member hashes                         PASS
Sony envelope/version/checksums                     PASS
PIT/BIT metadata freeze                             PASS
kernel unchanged                                    PASS
inner 4.bin XOR                                     PASS
rootfs semantic diff only /usr/local/bin/bdpprog    PASS
bdpdrv + franktel preserved                         PASS
approved bdpprog footprint confinement              PASS
whoami/omni records                                 PASS
ACL 8x8                                             PASS
usb_print semantics                                 PASS
immediate right5->right0 OMNI path                  PASS
right0->right5 downgrade                            PASS
independent audit                                   PASS
```

Reproducible scripts and frozen result summary live in `patches/cli-omni/`.

## Final 0260 functional delta

The dynamic `x_cli_passwd(6)` route is deliberately superseded. The only functional change from the previously audited 0260 candidate is:

```text
bdpprog file 0x00F75B74
F3 AD FF EB   BL x_cli_passwd(6)
00 00 A0 E3   MOV r0,#0
```

The existing Sony success path converts `r0=0` into right0. Final vs superseded candidate extracted `bdpprog` differs only at these four bytes.

Superseded candidate:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
DO NOT FLASH
```

The former host timestamp/cipher calculator is not part of the final 0260 product or acceptance path.

## Selective CLI output evidence

Final 0260 retains:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0 -> original write(fd,...)
usb_print fd<0  -> SerPrintStr(buffer)
d_diag_printf   -> normally quiet
```

Use `log_stop` temporarily for commands that need the diagnostic-direct route; use `log_stop_fn` to return to the quiet state. This is not the former global kernel/UI/playback flood.

## Gate A / AirPlay evidence

Canonical source guard:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 0x04
AUDIO = 0x09
```

Gate A is CLOSED/PASS. Accepted later audio target remains `PB_MEDIA_AUDIO_PARTY = 29`, LPCM S16 stereo, native sample-rate enum `1 = 44100`, upstream of the normal Sony SOUND EFFECT path.

## Archive policy

Large/proprietary binaries and raw chats remain in Drive. GitHub `main` is canonical; raw historical sources are secondary evidence.
