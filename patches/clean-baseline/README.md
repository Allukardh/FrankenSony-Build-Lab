# Clean M16.R.0257-derived baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Current canonical evidence: `docs/worklog/2026-09-12-clean-baseline-0258-physical-r1-fail-r2-fix.md`.

## Scope

The functional rootfs delta is intentionally minimal:

```text
official M16.R.0257-derived firmware
+ minimal persistent telnet hook in bdpprog
+ equal-length direct-root telnet command
+ /telnetd -> /usr/sbin/telnetd
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, key-debug kernel patch, or unrelated historical 0258/0259/0260 experiment belongs to this baseline.

## Important physical-test correction

The first 0258 build used:

```text
/bin/t -l /bin/sh &
/bin/t -> /usr/sbin/telnetd
```

Physical serial proved the hook executed but BusyBox rejected basename/argv[0] `t`:

```text
t: applet not found
```

That package SHA256 `211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88` is **REJECTED**.

The corrected same-version 0258 r2 uses:

```text
/telnetd -l/bin/sh&
/telnetd -> /usr/sbin/telnetd
```

Both Sony's original command and the corrected command are exactly 19 bytes. The following NUL is preserved.

## Pipeline

1. `patch_clean_root_telnet.py`
   - accepts only the exact official M16.R.0257 `bdpprog` SHA256;
   - validates the hook/cave preimage;
   - emits the proven 16-byte code hook;
   - replaces `/usr/sbin/telnetd &` with equal-length `/telnetd -l/bin/sh&`;
   - requires `/telnetd -> /usr/sbin/telnetd` in the rebuilt rootfs.

2. Rebuild SquashFS with the audited squashfs-tools-ng 1.0.0 route, preserving filesystem semantics/hardlinks and adding only the symlink above plus patched `bdpprog`.

3. `repack_mtk_clean.py`
   - accepts only the exact official extracted `4.bin`;
   - verifies official rootfs identity;
   - replaces partition ID 17;
   - updates BIT/PITIT offsets/sizes;
   - recomputes inner XOR-u32;
   - reparses the result before writing it.

4. `build_clean_sony.py`
   - accepts the exact archived Sony M16.R.0257 ZIP and validates official members by SHA256;
   - embeds the new `4.bin`;
   - stamps updater metadata M16.R.0258 consistently in main and motherboard BIN/ID;
   - recomputes raw XOR-u64 checksums/sizes;
   - clones official ZIP member order/compression metadata.

5. `audit_final_independent.py`
   - independently reopens the final ZIP;
   - validates version/checksum/size, MediaTek structure, exact rootfs and corrected `bdpprog`;
   - verifies official `bdpdrv.ko`, Heartily Demo preservation, `/telnetd` symlink and absence of stale `/bin/t`.

## Corrected clean-root bdpprog

```text
SHA256 d58e31b7a39bada49016b6689780f02dee21cca4e1c70c623af54843c2ce4d4b
MD5    731a8d3145c655ea6144fdafc9744884
```

## Current offline-audited 0258 r2 artifact

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 43e0046ac24d5f8d2359ee574cf2cb6799e1a818393ae8ba3b9799b1063528e4
MD5    125a651aa973098946c745129c9faf0b
```

Classification: **r2 offline build/audit PASS; physical Frank root/key-debug acceptance pending**.

The UI/runtime is intentionally allowed to remain Sony M16.R.0257. Updater metadata 0258 identifies this clean-baseline deployment. Do not consume 0259 for rebuild-only corrections; reserve it for a meaningful future feature deployment.
