# Frank 15 — local native baseline restored and actual loader binding

2026-12-11. Actual main 95a05ba327a4e61cc4a6dda39c18c4aca7e418c9 reconciled with local-first reaffirmation. Read current handoff, source feasibility and native base dependencies worklogs. No new CI. Existing REL reference guest failure remains wrapper-configuration-only, not runtime incompatibility.

## Local recovery — exact accepted image

Drive file ID 1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr metadata size107024599, MD5 223c624b712546838bfcd8bc58fad4a2, SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb matched. Downloaded via connected Drive to local workspace; actual independent sha256sum and md5sum on mounted ZIP matched. Recovered prior Frank14 read-only extraction script from operator export; restored omitted method parentheses (hexdigest/read_bytes/bytearray constructors). First attempt decoded exact rootfs but failed at bytearray.extend because constructor parentheses were absent; corrected and reran. Actual 4.bin SHA256 bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53; BIT17 rootfs 77791232 SHA256 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755; traversal2725 nondirectory paths. Local /mnt/data/frank-native (ephemeral; Drive exact ID/hash is durable recovery reference). No stock executable execution, proprietary upload, firmware mutation or target action.

Actual recovered files, bytes and SHA256:
- bdpprog 25946932 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
- libX2.so 4744648 a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b
- FunctionService.rel 92288 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a
- PseudoInputPlayer.rel 59345 902f518d1518e368e12875965acdc015a09db071aabd0f869a18256bc5884550
- DlnaRenderer.rel 20375 0a08ad19770f1e246a94d33236c442b7729a4437861ad88fd550978fecdafd2e
- ServiceActivator.rel 9304 29e3d0c880bbe8b66099b8117c488a3dd07bf362baaa4d3f382f90c7eb08c8ac
- bdpdrv.ko 8146864 d7ca981cf229876da7fd7be88c59cdf1bb144abce0823a357a3ba297b3887905
- osai.ko 64844 025d1a14e4b8fbc7152d50a9f2bfa4b62499b0b830a550364a34014cbed85970
- /lib/ld-2.12.2.so 122192 8724f39e1a583018ee0c209319016290cb5b499df30552a44259d610a59574ef
- /lib/libc-2.12.2.so 1205804 55907c050f289cef6389298b63cd0e91858e301758079d7e79ab222df7041144
- /lib/libdl-2.12.2.so 18152 f266fcd4c2d2383d5a3b4419140a85123edba127009b114303c3688e58d25e4f

## Actual native loader ABI, not generic musl analogue

GNU readelf2.44, LLVM objdump17.0.0, Python3.13.5. bdpprog PT_INTERP /lib/ld-linux.so.3; three recovered ELF32 ARM LE ET_DYN glibc components EABI5 flags0x05000002, v6KZ ARM/Thumb1 attributes. Actual libc string GNU C Library stable release version 2.12.2; libc and libdl Linux ABI notes2.6.27 (not proof of full kernel runtime compatibility). ld SONAME ld-linux.so.3, libc SONAME libc.so.6, libdl SONAME libdl.so.2. ld and libc two LOAD align0x8000. All three both SysV and GNU hash, REL relocations. Actual native libX2 DT_NEEDED libdl.so.2; four R_ARM_JUMP_SLOT relocations (offset -> matching libdl GLIBC_2.4 default FUNC value):
- dlopen 0x484b40 -> 0xd4c
- dlsym 0x487e7c -> 0xe58
- dlclose 0x4836e0 -> 0xde8
- dlerror 0x482378 -> 0x1108

Distinct matched internal GLIBC_PRIVATE relocations in libdl (offset -> actual provider symbol):
- _dl_sym JUMP_SLOT 0xc038 -> libc0xfd540
- _dl_vsym JUMP_SLOT 0xc018 -> libc0xfd480
- _rtld_global GLOB_DAT 0xc0ac -> ld0x25048 (2088-byte object)
- _rtld_global_ro GLOB_DAT 0xc08c -> ld0x24e00 (272-byte object)

Executed bounded local Python/readelf assertions for these eight import/relocation/export name-version pairs, 8/8 static matches. This is not dynamic resolution or full dependency closure. Disassembly of dlopen0xd4c shows alternate indirect call at0xdac and usual branch through helper0x1350 at0xd8c, conditional return; dlclose0xde8 likewise calls helper0x1350 at0xe10 or alternate indirect0xe24. Do not equate successful close with unload or callback drain. FunctionService actual version definition VERS_1.0; version needs libc GLIBC_2.4, libstdc++ GLIBCXX_3.4/CXXABI_1.3 and libgcc_s GCC_3.5; prior inert fixture uses own VERS_1.0, no DT_NEEDED. This independently confirms exact native dynamic-loader family and version coupling; a musl reference guest cannot reproduce those GLIBC_PRIVATE dependencies or Sony X2 lifecycle. No glibc replacement or private calls proposed. Native loader qualification can later use exact matching local userspace if isolated emulator actually available; do not introduce new product libc or delay native admission on auxiliary musl CI.

Current local clang/LLVM objdump/readelf available; qemu-arm/system-arm absent, Python unicorn/capstone/qiling/elftools absent. Prior host27/27 retained, not rerun. No new runtime test, emulator, CI or physical evidence.

Next: now that actual accepted native inputs are locally accessible, prioritize a distinct legitimate A01/A02 software-origin/own-identity discriminator rather than generic loader enumeration. A01 source/API seam and A02 actual admission/effective same-app transition remain unproved; if no distinct evidence, record precise blocker and compare remaining D-030 alternatives. B03 lower retirement still pending, P0 separate authorization/P1 held. All16 routes retained, B2-A/B2-B OPEN, C BLOCKED, 0261 reserved, 0260 unchanged; D-031/032/033 preserved.
