# AirPlay patches

These patches are preserved because they document real protocol investigation. Their presence in `main` does **not** mean every patch remains part of the final accepted build.

## Files

### `classic-defer-play-lock.py`

Historical Classic-session investigation around play-lock timing. Keep as evidence. The final decisive TEST5 blocker was Apple-Challenge/entropy behavior, not a generic play-lock failure.

### `tinysvcmdns-qu-unicast.py`

Implements/tests QU/mDNS unicast behavior. Useful protocol evidence, but QU was not the decisive blocker for the successful Classic session.

## Rule

Do not infer the current Shairport patchset by listing this directory. The accepted transport baseline and hashes are recorded in `../docs/CANONICAL_STATE.md`; future reproducible build work should explicitly document which patches are applied and which historical patches are no longer required.
