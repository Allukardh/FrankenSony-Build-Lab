# M16.R.0260 — selective CLI + FRANK_OMNI reproducible build

This directory contains the text-only/reproducible pipeline for the **corrected M16.R.0260 replacement**. Proprietary Sony binaries are not committed.

## Input

Canonical accepted 0259 updater supplied externally:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Exact squashfs-tools-ng 1.0.0 artifact is required.

## Why the 0260 pipeline changed

The first 0260 artifact physically proved that `omni` successfully changed right5 -> right0, but `whoami` and `omni` then became `Invalid command`.

Root cause: `_search_tbl()` has two access filters. The old pipeline patched only the later one at file `0x00F76CB8`. The corrected pipeline patches both:

```text
early ACL  file 0x00F76A08..0x00F76A27
late ACL   file 0x00F76CB8..0x00F76CD7
```

Both now grant right0 classes0..7 while preserving native Sony semantics for rights1..7.

## Pipeline

```text
extract_0259_components.py
 -> build_bdpprog_0260.py
 -> build_rootfs_0260.py twice (A/B)
 -> repack_4_0259_to_0260.py twice (A/B)
 -> build_package_0260.py twice (A/B)
 -> audit_0260_independent.py
```

Every stage validates exact input and output hashes.

## Corrected identities

```text
bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs  5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin   bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
ZIP     a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
```

Corrected package:

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size 107024599
```

## Same-version replacement policy

The failed package SHA256 `0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342` is superseded and must not be used.

The version remains `M16.R.0260`. M16.R.0261 remains reserved for AirPlay integration after corrected 0260 physical acceptance.
