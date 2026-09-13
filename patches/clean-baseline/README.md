# Clean M16.R.0257-derived baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Current authority: `docs/worklog/2026-09-13-r4-rejected-ui-trace-correction.md`.

## Scope

The clean baseline is intentionally minimal:

```text
official M16.R.0257-derived firmware
+ proven 16-byte persistent launch hook in bdpprog
+ short wrapper command inside Sony's original 19-byte string allocation
+ /bin/franktel wrapper invoking the physically proven telnetd argv
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, IFCON key-debug patch, serial-print suppression, or unrelated historical 0258/0259/0260 experiment belongs to the clean baseline.

## r3 clean design — PHYSICAL PASS

Keep Sony's BusyBox telnetd unchanged and preserve the historically proven argv exactly:

```text
bdpprog command slot:
/bin/franktel &

rootfs wrapper /bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Physical Frank result: **PASS**. TCP/23 opens directly to root `#`, without username/password.

Properties:

- rebuilt from exact official M16.R.0257;
- same physically proven 16-byte startup hook/timing;
- command mutation stays wholly inside Sony's original 19-byte allocation;
- following NUL and `telnetd invoked ok` remain byte-identical to official;
- `/usr/sbin/telnetd` remains byte-identical official;
- no BusyBox alias trick.

## Serial/UI trace correction

The historical `aw2s_input_key` / `aw2s_input_kongge` output was repeatedly described as a persistent "key-debug avalanche". That interpretation is superseded.

Runtime probing on physical r3 proved the actual `bdpdrv.ko` IFCON key-debug byte was already OFF:

```text
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
```

The original Cherry/DeepSeek evidence also shows the first captured "flood" on a boot that explicitly reported:

```text
Not Force UPG mode!
enable log
```

and the user described the terminal output as appearing when interacting with the Frank. The strings themselves are ordinary `bdpprog` UI trace sites in `pb_normal_view_key_ui()`.

Therefore these lines are **not accepted as evidence that DeepSeek left IFCON key-debug enabled**, and they are not a clean-baseline defect to patch out.

### r4 — REJECTED, NEVER FLASH

A temporary r4 candidate replaced two original Sony `c_dbg_stmt()` callsites with ARM NOPs to suppress:

```text
aw2s_input_key= %d
aw2s_input_kongge= %d
```

That build was audited correctly at the byte/package level, but the product premise was wrong: it would remove original Sony diagnostic/UI trace behavior rather than restore a proven altered state. It was never physically flashed and is permanently rejected.

Do not reintroduce the two-NOP patch into the clean baseline.

## Pipeline

1. `patch_clean_root_telnet.py`
   - accepts only exact official M16.R.0257 `bdpprog` SHA256;
   - validates hook/string preimages;
   - emits the proven 16-byte launch hook;
   - installs `/bin/franktel &` only inside the original 19-byte command slot;
   - asserts adjacent diagnostic text remains unchanged.

2. Rebuild SquashFS with squashfs-tools-ng 1.0.0, gzip, preserving hardlinks through the established `sqfs2tar -r .` -> tar -> `tar2sqfs -c gzip` route. Add only patched `bdpprog` and executable `/bin/franktel`.

3. `repack_mtk_clean.py` updates rootfs partition ID 17, BIT/PITIT and MediaTek inner XOR.

4. `build_clean_sony.py` rebuilds the Sony container from archived official 0257 and stamps updater metadata `M16.R.0258` consistently.

5. `audit_final_independent.py` reopens the package and verifies Sony MAIN/MB checksums, embedded 4.bin/rootfs, wrapper bytes, official telnetd identity, exact patch boundaries, official `bdpdrv.ko`, Heartily Demo, BIT/PITIT and checksum layers.

## Canonical r3 identities

```text
bdpprog
MD5    ef89fe9653bb4f509a9d320c3ac53a00
SHA256 b76e1876e380d0ccaccf1cbe576875307b6293ebe876dc3197532561c699879b

rootfs
SHA256 446d36b96e0a26eef76ca885a109b50b7ec0327534db050559000c0d4cdcf20b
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

Classification: **r3 OFFLINE BUILD/AUDIT PASS + PHYSICAL TELNET PASS. Clean baseline accepted.**

The UI/runtime remains Sony M16.R.0257-derived. Rebuild-only corrections stay under updater metadata 0258; reserve 0259 for the next meaningful feature deployment, expected AirPlay integration.
