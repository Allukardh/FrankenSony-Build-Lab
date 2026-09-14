# M16.R.0260 — physical acceptance

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Status:** **PHYSICAL PASS / CLOSED**  
**Accepted package:** corrected same-version M16.R.0260 replacement

## 1. Accepted artifact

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

This remains **M16.R.0260**. M16.R.0261 remains reserved for AirPlay integration.

## 2. Physical OMNI acceptance

Observed after reboot/login:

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

Therefore:

```text
right5 / boot -> omni -> right0 / FRANK_OMNI     PASS
right0 / FRANK_OMNI -> omni -> right5 / boot     PASS
whoami in FRANK_OMNI                              PASS
whoami after downgrade                            PASS
```

No second password, timestamp challenge or host helper is used. FRANK_OMNI remains RAM/session-only.

## 3. Post-login timing observation

During one reboot/login sequence, issuing `whoami` immediately after the first `Command>` produced a single:

```text
Invalid command
```

A second `whoami`, still before any `omni`, returned `boot`. A separate reboot proved that `omni` can be the very first command and succeeds immediately.

A final controlled test waited more than 5 seconds after `Command>` before the first `whoami`:

```text
CLI is ON
Booting mode
===========
Command>whoami

boot
```

Conclusion: this is a short **post-authentication settling/timing quirk**, not an ACL or OMNI defect. No firmware patch is justified for it. Operationally, allow a few seconds after the initial `Command>` before the first `whoami` if a deterministic identity check is desired.

## 4. Corrective history

The first 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

is **PHYSICAL FAIL / SUPERSEDED / DO NOT USE**. Its right5->right0 elevation succeeded, but command lookup after entering right0 failed because only the late `_search_tbl()` ACL filter had been patched.

The accepted corrected 0260 added the same right0-universal exception to the early ACL block at:

```text
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
```

The corrective `bdpprog` differs from the physically failed 0260 only in that 32-byte block. Offline A/B rebuild and the independent auditor cover both ACL paths.

## 5. Canonical state after acceptance

```text
M16.R.0259 -> accepted historical reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration
```

Gate A v5 remains **PHYSICAL PASS / CLOSED**.

Gate B is now **READY / NEXT** and may resume in Chat 09 exactly where it was intentionally paused:

```text
AUDIO(9) guard
 -> PARTY 44.1 kHz configuration
 -> start native PARTY lifecycle
 -> verify state/source
 -> stop PARTY
 -> verify clean stop/source
```

Gate B contains zero PCM. Gate C remains the first controlled native PCM gate.

Do not reopen the 0260 CLI/OMNI workstream unless contradictory physical evidence appears.
