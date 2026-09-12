# Clean M16.R.0257-derived baseline tooling

These scripts reproduce and audit the project-controlled clean-root baseline for Frank without committing proprietary Sony binaries.

Canonical evidence and final hashes are in `docs/worklog/2026-09-12-clean-baseline-build-pass.md`.

## Scope

The accepted functional rootfs delta is intentionally minimal:

```text
official M16.R.0257-derived firmware
+ minimal persistent telnet hook in bdpprog
+ equal-length direct-root telnet command
+ /bin/t -> /usr/sbin/telnetd
```

No region-free change, Sony-host block, Force-UPG/fast-init edit, key-debug kernel patch, or other historical 0258/0259/0260 experiment belongs to this baseline.

## Pipeline

1. `patch_clean_root_telnet.py`
   - accepts only the exact official M16.R.0257 `bdpprog` SHA256;
   - validates the hook/cave preimage;
   - emits the proven 16-byte code hook;
   - replaces `/usr/sbin/telnetd &` with equal-length `/bin/t -l /bin/sh &`;
   - requires `/bin/t -> /usr/sbin/telnetd` in the rebuilt rootfs.

2. Rebuild the SquashFS with the audited squashfs-tools-ng 1.0.0 route documented in the worklog, preserving filesystem semantics/hardlinks and adding only the symlink above plus the patched `bdpprog`.

3. `repack_mtk_clean.py`
   - accepts only the exact official extracted `4.bin`;
   - verifies the embedded official rootfs identity;
   - replaces partition ID 17;
   - updates BIT/PITIT offsets/sizes;
   - recomputes the inner XOR-u32 trailer;
   - reparses the result before writing it.

4. `build_clean_sony.py`
   - accepts the exact archived Sony M16.R.0257 ZIP and validates all four official update members by SHA256;
   - embeds the new `4.bin`;
   - sets the minimum updater-visible version M16.R.0258 consistently in main and motherboard BIN/ID metadata;
   - recomputes raw XOR-u64 checksums and sizes;
   - clones the official ZIP member order/compression metadata.

5. `audit_final_independent.py`
   - is deliberately separate from the builder;
   - reopens the final ZIP and independently checks version/checksum/size, inner MediaTek structure, exact embedded rootfs, exact clean `bdpprog`, official `bdpdrv.ko`, Heartily Demo preservation and `/bin/t` symlink.

## Exact clean-root bdpprog

```text
SHA256 6560bda52a63ddd361ec8700033d41914855915d699d8c6302cd78569b08e557
MD5    3a91fb71d0401629035b0188e316e109
```

## Final offline-audited updater artifact

```text
UPDATA_M16R0258_CLEAN_ROOT.zip
SHA256 211964fbe78dff6edb2aa01ea3a84ae1ad3e6a83be4e5e2b199dae95cdb2da88
MD5    a5d6fd030413fc08fea17e48f31b611c
```

Classification: **offline build/audit PASS; physical Frank acceptance pending**.

Do not treat this as a runtime PASS until the normal Sony UI/CD update has passed direct-root telnet, binary identity and key-debug cold-boot acceptance tests.
