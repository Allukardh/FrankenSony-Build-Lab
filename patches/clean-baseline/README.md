# Clean M16.R.0257-derived baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Current authority: `docs/worklog/2026-09-13-clean-baseline-r4-serial-avalanche-forensics.md`.

## Scope

The functional rootfs delta is intentionally minimal:

```text
official M16.R.0257-derived firmware
+ proven 16-byte persistent launch hook in bdpprog
+ short wrapper command inside Sony's original 19-byte string allocation
+ /bin/franktel wrapper invoking the physically proven telnetd argv
+ two ARM NOPs that silence the proven stray key-UI debug prints
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, key-debug kernel patch, or unrelated historical 0258/0259/0260 experiment belongs to this baseline.

## Telnet history and r3 physical acceptance

The physically stable historical direct-root command was:

```text
/usr/sbin/telnetd -l /bin/sh &
```

The legacy 0259/0260 replacement exceeded Sony's 19-byte command allocation and overwrote the beginning of the adjacent diagnostic string `telnetd invoked ok`. r3 preserved the same proven argv through a short wrapper:

```text
bdpprog command slot:
/bin/franktel &

rootfs wrapper /bin/franktel:
#!/bin/sh
exec /usr/sbin/telnetd -l /bin/sh
```

Physical result on Frank: **PASS**. TCP/23 accepts and opens a direct root `#` shell with no login/password prompt.

Rejected attempts remain rejected:

- r1 `/bin/t -l /bin/sh &` -> physical `t: applet not found` because Sony telnetd is BusyBox multicall and dispatches from argv[0].
- r2 `/telnetd -l/bin/sh&` -> updater accepted but TCP/23 refused; exact failure was not captured, so do not invent one.

## Serial avalanche forensics — key-debug hypothesis closed

The repeated serial output survived the clean r3 rootfs and was historically labelled “key debug”. A dedicated read-only runtime probe used the already validated Sony `/dev/kmem` ioctl+mmap ABI and read the exact `bdpdrv.ko` global:

```text
BDPDRV_BSS=0xbf6dd2c0
KEYDBG_KVA=0xbf7e0c5a
KEYDBG_VALUE=0
KEYDBG_STATE=OFF
```

Therefore `b_s_key_debug` is not the cause of the observed avalanche. Do not manipulate `keycheck_fn`, `b_s_key_debug`, or `fast_init_param` to fix these lines.

Static reverse of the exact M16.R.0257-derived `bdpprog` traced the real output:

```text
aw2s_input_key= %d
aw2s_input_kongge= %d
```

to `pb_normal_view_key_ui()`, where two unconditional `c_dbg_stmt()` calls print them. The return values are unused. r4 replaces only the two BL instructions with ARM NOP (`00 00 A0 E1`):

```text
file offset 0x005B3B40: 44 F8 26 EB -> 00 00 A0 E1
file offset 0x005B3B7C: 35 F8 26 EB -> 00 00 A0 E1
```

A global debug disable was deliberately rejected because it would hide unrelated Sony diagnostics.

## Pipeline

1. `patch_clean_root_telnet.py`
   - accepts only the exact official M16.R.0257 `bdpprog` SHA256;
   - validates telnet hook/string preimages;
   - emits the proven 16-byte launch hook;
   - installs `/bin/franktel &` only inside the original 19-byte command slot;
   - asserts the adjacent log string remains unchanged;
   - validates the two exact key-UI debug-call preimages and NOPs only those calls;
   - asserts the resulting r4 `bdpprog` SHA256.

2. Rebuild SquashFS from the official rootfs with squashfs-tools-ng 1.0.0, compressor `gzip`, preserving hardlinks through the `sqfs2tar -r .` -> tar -> `tar2sqfs -c gzip` route. Add only patched `bdpprog` and executable `/bin/franktel`.

3. `repack_mtk_clean.py` updates rootfs partition ID 17, BIT/PITIT and MediaTek inner XOR.

4. `build_clean_sony.py` rebuilds the exact Sony container from the archived official 0257 ZIP and stamps updater metadata `M16.R.0258` consistently.

5. `audit_final_independent.py` reopens the final ZIP and verifies wrapper bytes, official Sony telnetd identity, exact patch boundaries, official `bdpdrv.ko`, Heartily Demo, BIT/PITIT and both Sony checksum layers. The r4 audit additionally confirmed R3->R4 semantic SquashFS delta is only `/usr/local/bin/bdpprog` and the executable differs by exactly eight bytes.

## Current r4 identities

```text
bdpprog
MD5    d07c81cf3235b85006aa2aa2caafa395
SHA256 f3d19cee5a36c4a43e594d152baccdda007c0d0345d7344ceb021c41a88a4bfc

rootfs
SHA256 afe1d1f65ba841ce4bd33bfa1839e0f0b63c6be0dfff3750d0bdd70646a0a892
size   77,791,232

4.bin
SHA256 80f3b169fef3112c2fa985a540e35df16505f3af56f7e19a64384d8cd7ff847d
size   80,972,848
inner XOR-u32 0x707130fa

UPDATA_M16R0258_CLEAN_ROOT_R4.zip
SHA256 bb7a458099c44d9da7377fe4929f36db5c6e00266c833a975894c35c42dc6280
MD5    086705fef3dfa7b8c0122aacca889d89
size   107,024,030
```

Independent reverse audit: **PASS**.

Classification: **r3 telnet PHYSICAL PASS; r4 offline build/audit PASS; r4 serial-noise physical acceptance pending**.

The UI/runtime remains Sony M16.R.0257-derived. Rebuild-only corrections stay under updater metadata 0258; reserve 0259 for the next meaningful feature deployment, expected AirPlay integration.
