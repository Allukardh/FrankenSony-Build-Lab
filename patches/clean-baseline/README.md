# Clean M16.R.0257-derived baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Current authority: `docs/worklog/2026-09-12-clean-baseline-0258-r3-deepseek-telnet-forensics.md`.

## Scope

The functional rootfs delta is intentionally minimal:

```text
official M16.R.0257-derived firmware
+ proven 16-byte persistent launch hook in bdpprog
+ short wrapper command inside Sony's original 19-byte string allocation
+ /bin/franktel wrapper invoking the physically proven telnetd argv
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, key-debug kernel patch, or unrelated historical 0258/0259/0260 experiment belongs to this baseline.

## What the historical 0259/0260 actually did

The physically stable direct-root command was:

```text
/usr/sbin/telnetd -l /bin/sh &
```

It worked, but it was longer than Sony's original 19-byte command allocation. In the preserved `rootfs_v2` `bdpprog`, it overwrote the beginning of the adjacent diagnostic string:

```text
official:
/usr/sbin/telnetd &\0telnetd invoked ok\0...

historical 0259/0260:
/usr/sbin/telnetd -l /bin/sh &\0oked ok\0...
```

The collateral bytes were diagnostic text, which explains why the historical telnet was physically stable despite the dirty overwrite.

## Rejected 0258 attempts

r1:

```text
/bin/t -l /bin/sh &
/bin/t -> /usr/sbin/telnetd
```

Physical result: `t: applet not found`, because Sony's `/usr/sbin/telnetd` is BusyBox 1.17.2 multicall and dispatches from argv[0].

r2:

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Physical result: connection refused. This compressed argv syntax was never historically validated and is rejected.

## r3 clean design

Keep the Sony BusyBox telnetd completely unchanged and preserve its historical argv exactly:

```text
bdpprog command slot:
/bin/franktel &

rootfs wrapper /bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Properties:

- `bdpprog` mutation stays entirely inside Sony's original 19-byte command allocation;
- unused bytes are NUL-filled;
- the following NUL and `telnetd invoked ok` string remain byte-identical to official;
- `/usr/sbin/telnetd` remains the exact official Sony/BusyBox file;
- telnetd receives the same `-l /bin/sh` argv physically proven in 0259/0260;
- no `/bin/t` or `/telnetd` alias is required.

## Pipeline

1. `patch_clean_root_telnet.py`
   - accepts only the exact official M16.R.0257 `bdpprog` SHA256;
   - validates code/string preimages;
   - emits the proven 16-byte launch hook;
   - installs `/bin/franktel &` only inside the original 19-byte command slot;
   - asserts the adjacent log string remains unchanged.

2. Rebuild SquashFS from the official rootfs with squashfs-tools-ng 1.0.0, compressor `gzip`, preserving hardlinks through the `sqfs2tar -r .` -> tar -> `tar2sqfs -c gzip` route. Add only patched `bdpprog` and executable `/bin/franktel`.

3. `repack_mtk_clean.py` updates rootfs partition ID 17, BIT/PITIT and MediaTek inner XOR.

4. `build_clean_sony.py` rebuilds the exact Sony container from the archived official 0257 ZIP and stamps updater metadata `M16.R.0258` consistently.

5. `audit_final_independent.py` reopens the final ZIP and verifies the wrapper bytes, original Sony telnetd identity, exact patch boundaries, official `bdpdrv.ko`, Heartily Demo, BIT/PITIT and both Sony checksum layers.

## Current r3 identities

```text
bdpprog
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b

rootfs
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20
size   77,791,232

4.bin
SHA256 06ddf8bb3b59ccc8a120dd4227348bf8653adf33e2afdde3343eefc41c58bd53
size   80,972,848
inner XOR-u32 0x0d9f8d55

UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 54383dfacf1b82c239bbdc57802d04b68bf72847e0d16ea62e88ec7aa936a9d0
MD5    758dab309f2e17cf98173c7a5814b6b8
size   107,023,773
```

Classification: **r3 offline build/audit PASS; physical Frank telnet acceptance pending**.

The UI/runtime remains Sony M16.R.0257-derived. Rebuild-only corrections stay under updater metadata 0258; reserve 0259 for the next meaningful feature deployment.
