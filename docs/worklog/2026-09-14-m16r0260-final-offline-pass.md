# M16.R.0260 — historical first-artifact offline PASS (SUPERSEDED)

**Date:** 2026-09-14  
**Historical status:** offline PASS at the time; later **PHYSICAL FAIL**  
**Do not use this file as release authority.**

The artifact documented here was:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

It passed the then-current offline build/audit but failed physical OMNI acceptance:

```text
whoami -> boot
omni   -> Access right change successful!
whoami -> Invalid command
omni   -> Invalid command
```

Root cause: `_search_tbl()` contains two independent access-right filters. This first artifact patched only the later block at file `0x00F76CB8`; the earlier block at `0x00F76A08` remained stock and rejected class5 `whoami`/`omni` after right0 elevation.

This artifact is **SUPERSEDED / DO NOT USE**.

Current authority:

```text
docs/worklog/2026-09-14-m16r0260-physical-fail-corrective-pass.md
docs/CANONICAL_STATE.md
```

The corrected replacement intentionally remains **M16.R.0260**; M16.R.0261 stays reserved for AirPlay.

The original detailed offline-pass record remains recoverable in Git history prior to this supersession marker.
