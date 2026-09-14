# M16.R.0260 FINAL — selective CLI + FRANK_OMNI reproducible build

This directory contains the text-only/reproducible pipeline for the final M16.R.0260 package. Proprietary Sony binaries are not committed.

## Input

Canonical accepted 0259 updater supplied externally:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

Exact squashfs-tools-ng 1.0.0 artifact retained by the repository workflow. The audited tool hashes include:

```text
gensquashfs 7a7d66c8f7885432f9e1b20c6a5589d880ddc6d236abed4fef4d68864d4ba480
rdsquashfs  be8a725f1c29ac0f6664a054f8886ba41af309c04ad0ee7bcec4511057ce8640
sqfs2tar    a1990afae5c094d54597693a0e690f25332dbfe9dc437d4c8083f3eb538d7edb
sqfsdiff    2b1a2c560e411cac45da608aed9818e9cbb0c8ef39aafc65b70feeed664f85f6
tar2sqfs    e079982e64c3b320c36d671022d3a369e32386914f7194184a9c6704829b8af7
commit      8023273eff4f203d2576f5babf2d1d20d5c8acf5485198c8e5f041523f36b0d2
```

## Pipeline

```text
extract_0259_components.py
 -> build_bdpprog_0260.py
 -> build_rootfs_0260.py twice (A/B)
 -> repack_4_0259_to_0260.py twice (A/B)
 -> build_package_0260.py twice (A/B)
 -> audit_0260_independent.py
```

Each stage validates the exact accepted input hash and the canonical output hash. The portable pipeline was re-run from the accepted 0259 ZIP and reproduced the final `bdpprog`, rootfs, `4.bin` and updater ZIP byte-for-byte.

`build_bdpprog_0260.py` uses exact preimage checks. The final OMNI simplification is only:

```text
file 0x00F75B74
F3 AD FF EB -> 00 00 A0 E3
BL x_cli_passwd(6) -> MOV r0,#0
```

## Final identities

```text
bdpprog 967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c
rootfs  d59996ea49323b9210e3b0429b140c19383839d2efcbba6373626cf65f9edbed
4.bin   cb360802134dfaefaffddf2399675490c64e4eb14e6af08e8f4b83ab212bfc85
ZIP     0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

The final ZIP is authorized for physical acceptance only after the independent audit reports every check PASS.
