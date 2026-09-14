# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub `main` is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history.

## Start here

1. `docs/CANONICAL_STATE.md` — exact current state.
2. `docs/worklog/2026-09-14-m16r0260-physical-acceptance.md` — accepted 0260 physical baseline and timing note.
3. `docs/worklog/2026-09-14-m16r0260-physical-fail-corrective-pass.md` — first 0260 physical failure, root cause and correction.
4. `patches/cli-omni/README.md` — reproducible 0259 -> accepted corrected 0260 build chain.
5. `docs/ROADMAP.md` and `docs/EVIDENCE_INDEX.md`.

## Accepted physical baseline — M16.R.0260

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted behavior:

```text
Ctrl+C -> bp2012somt80 -> right5 / boot
omni                    -> right0 / FRANK_OMNI immediately
omni                    -> right5 / boot immediately
```

Physical sequence passed:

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

The corrected firmware universalizes right0 in both `_search_tbl()` ACL paths while preserving Sony semantics for rights1..7. Selective `usb_print`, quiet global UART, persistent root telnet architecture and direct CLI TX remain inherited from the accepted 0259 baseline.

## Post-login timing note

A single immediate `whoami` issued right after the first `Command>` may race the post-authentication settling window and return `Invalid command`. This is not an ACL/OMNI defect:

- a second `whoami` before any `omni` returns `boot`;
- `omni` works as the very first command after reboot/login;
- after waiting >5 seconds, the first `whoami` returns `boot`.

For a deterministic identity check, allow a few seconds after the first `Command>` before `whoami`.

## Superseded 0260 artifacts

```text
0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / DO NOT USE

36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
OLDER SUPERSEDED CANDIDATE / DO NOT USE
```

## Version policy / next work

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration
```

Gate A is **PHYSICAL PASS / CLOSED**. Gate B is now **READY / NEXT** and resumes in Chat 09. Gate C remains blocked until Gate B passes.
