# Legacy firmware work — quarantine boundary

This directory records what the current project intentionally does **not** trust yet.

## Installed reality

The Frank currently runs a custom firmware identified as **M16.R.0260**. It provides working persistent access, but it is not accepted as a trusted implementation baseline.

The real installed `bdpprog` was identified physically as:

```text
MD5 9ef93a4d6008baab837c77423dadfb1b
```

through `/usr/local/bin/bdpprog`, `/mnt/rootfs_normal/usr/local/bin/bdpprog` and `/proc/756/exe`.

That hash differs from both the official M16.R.0257 binary and the preserved known historical 16-byte telnet patch. This result triggered an early clean-baseline reset before AirPlay runtime Gate A continues.

## Why 0258/0259/0260 remain quarantined

Those builds were produced under the former DeepSeek/Cherry workflow, with accumulated experiments involving firmware repack, telnet/root behavior, fast-init/Force UPG, key-debug investigation, region settings, Sony endpoint blocking and other changes.

The historical records are valuable, but they contain a mixture of:

- validated behavior;
- exploratory patches;
- incomplete reversals;
- later corrections;
- changes whose final persistent state is not fully reconciled.

The project therefore classifies that body of work as:

```text
LEGACY-UNAUDITED
```

## Clean baseline reset — ACTIVE NOW

The operator explicitly chose not to wait until after AirPlay completion to clean the firmware baseline.

Current target:

```text
official M16.R.0257
+ persistent telnet root only
+ direct root shell, no username/password
+ no unrelated legacy modifications
```

This is deliberately narrower than a full legacy-feature rebuild. It exists so continuing AirPlay work happens on a firmware whose intentional changes are known and reproducible.

A minimal telnet design candidate is under audit:

```text
bdpprog: validated historical 16-byte hook structure
command string:
  /usr/sbin/telnetd &
  -> /bin/t -l /bin/sh &
rootfs:
  /bin/t -> /usr/sbin/telnetd
```

The replacement string is the same 19-byte length as the original. This design is not accepted until regenerated from official 0257, repacked and diff-audited.

## Update boundary

The intended installation method is the physically proven normal Sony path:

```text
final package -> CD -> update from Frank UI
```

Do not use telnet to write NAND/MTD/UBI as a shortcut.

The historical version-bump/repack scripts and 0259/0260 BIN/ID files may be mined as evidence, but the current project must independently establish updater-visible version/checksum semantics before selecting a new package version. `0261` is not assumed.

See `docs/worklog/2026-09-12-clean-baseline-pivot.md`.

## What may be reused from legacy work

Only facts independently revalidated under the current process may be promoted. Examples include exact update-container structure, checksum algorithms, or code changes confirmed directly against exact artifacts.

Do not copy an old patch merely because current 0260 boots with it.

## Remaining legacy audit after AirPlay

Once the clean 0257-derived root baseline is established and AirPlay Classic is complete, independently evaluate the rest of the former 0258/0259/0260 feature set:

1. inventory historical persistent changes not part of the new clean baseline;
2. classify each as required, useful, diagnostic, failed or removable;
3. re-reverse/reimplement desired functionality rather than blindly copying patches;
4. reconcile fast-init/Force UPG behavior;
5. re-evaluate Sony endpoint/update policy;
6. re-evaluate region-free behavior;
7. remove debug/temporary behavior;
8. perform security review;
9. produce the eventual fully consolidated reproducible firmware with rollback/runbook/hashes.

## Source policy

Old Drive files, chats, archived MDs and Cherry SQLite may be mined as evidence leads. The final accepted implementation and documentation must live in this GitHub repository.
