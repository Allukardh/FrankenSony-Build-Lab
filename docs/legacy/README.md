# Legacy firmware work — quarantine boundary

This directory records what the current project intentionally does **not** trust yet.

## Installed reality

The Frank currently runs a custom firmware identified as **M16.R.0260**. It provides the working environment from which the present AirPlay engineering is being performed, including persistent access that makes current work practical.

That does **not** make the historical 0258/0259/0260 implementation canonical engineering.

## Why it is quarantined

Those builds were produced under the former DeepSeek/Cherry workflow, with accumulated experiments involving firmware repack, telnet/root behavior, fast-init/Force UPG, key-debug investigation, region settings, Sony endpoint blocking and other changes.

The historical records are valuable, but they contain a mixture of:

- validated behavior;
- exploratory patches;
- incomplete reversals;
- later corrections;
- changes whose final persistent state is not yet fully reconciled.

The current project therefore classifies that body of work as:

```text
LEGACY-UNAUDITED
```

## What may be reused before the audit

Only facts that are independently revalidated during current work may be promoted into canonical docs. Example: an exact rootfs library path or binary ABI observed in the M16.R.0257 baseline may be used for AirPlay if independently checked from the exact artifact.

Do not promote an old patch merely because the current 0260 boots with it.

## Planned audit trigger

After the operator declares:

```text
airplay concluido
```

perform a clean firmware audit/rebuild under current methodology.

Expected future workstream:

1. establish exact official 0257 baseline hashes and update layout;
2. inventory the currently installed 0260 persistent changes;
3. diff/classify every modification as required, useful, diagnostic, failed or removable;
4. re-reverse/reimplement desired functionality rather than blindly copying legacy patches;
5. remove debug/temporary behavior;
6. reconcile fast-init/Force UPG state;
7. re-evaluate Sony endpoint blocking;
8. re-evaluate region-free independently;
9. review persistent root/telnet security;
10. produce a clean reproducible final firmware plus rollback/runbook/hashes.

## Source policy during that future audit

Old Drive files, chats, archived MDs and Cherry SQLite may be mined as evidence leads. The final accepted implementation and documentation must live in this GitHub repository.

Until that audit starts, do not expand this directory with speculative reconstructions of 0258/59/60. Keeping the quarantine small is intentional.
