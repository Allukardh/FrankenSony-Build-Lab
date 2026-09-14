# FrankenSony / Frank — Canonical Build Lab

Engineering repository for the Sony BDV-E2100 **Frank**.

> **Canonical rule:** GitHub `main` is the authoritative live state. Google Drive is archive/delivery for large binaries, firmware images, dumps and raw history.

## Start here

1. `docs/CANONICAL_STATE.md` — exact current state and active physical gate.
2. `docs/worklog/2026-09-14-m16r0260-physical-fail-corrective-pass.md` — 0260 physical failure, root cause and corrected replacement.
3. `patches/cli-omni/README.md` — reproducible 0259 -> corrected 0260 build chain.
4. `docs/worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md` — accepted 0259 baseline.
5. `docs/ROADMAP.md` and `docs/EVIDENCE_INDEX.md`.

## Physical state

Frank is currently running **M16.R.0260**, but the first 0260 artifact failed the OMNI physical acceptance and is therefore superseded.

Observed physical sequence:

```text
whoami -> boot
omni   -> Access right change successful!
whoami -> Invalid command
omni   -> Invalid command
```

The elevation itself succeeded. The failure was parser reachability after entering right0.

## Root cause

`_search_tbl()` contains **two independent access-right filters**. The first 0260 patched only the later filter:

```text
late filter
VA   0x00F7ECB8
file 0x00F76CB8
```

An earlier filter remained stock:

```text
early filter
VA   0x00F7EA08
file 0x00F76A08
```

After `omni` changed right5 -> right0, that early stock filter still rejected class5 `whoami`/`omni`, producing `Invalid command`.

## M16.R.0260 corrected replacement — OFFLINE PASS

The version is **not bumped**. This artifact replaces the failed 0260.

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Corrected component identities:

```text
bdpprog SHA256 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs  SHA256 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin   SHA256 bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel  SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Corrective delta relative to the physically tested failed 0260 `bdpprog`:

```text
ONLY file 0x00F76A08..0x00F76A27 changes (32 bytes)
```

Both access filters now implement:

```text
right0 / FRANK_OMNI -> classes 0..7
rights1..7          -> native Sony semantics
```

All intended 0260 features remain unchanged: selective `usb_print`, quiet global UART, root telnet, direct CLI TX, `whoami` class5, immediate `omni` right5->right0 and immediate `omni` right0->right5.

## Superseded 0260 artifacts

```text
0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / DO NOT USE

36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
OLDER SUPERSEDED CANDIDATE / DO NOT USE
```

## Version policy

```text
M16.R.0259 -> accepted reset-proof physical baseline
M16.R.0260 -> CLI/FRANK_OMNI release; stays 0260 until physical acceptance passes
M16.R.0261 -> reserved for AirPlay integration after 0260 acceptance
```

Do not resume PARTY/PCM/Gate B until the corrected 0260 passes physical acceptance.
