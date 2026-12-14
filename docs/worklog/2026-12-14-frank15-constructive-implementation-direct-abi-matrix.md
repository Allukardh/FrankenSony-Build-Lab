# Frank 15 — constructive implementation feasibility and direct ABI matrix

2026-12-14. Actual main 0549dc39ec40edc99e3e5c9cba3555372c4e5931 reconciled, live cursor, prior external lifetime and integration/reply ledgers, working agreement read. Actual local hashes independently checked: FunctionService.rel 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a; libX2.so a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b; bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186; BIT17 rootfs 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755. PREPARED 684dde6d5fe525d2d86f83249ba0278c2f8791ae verified before new provider extraction/matrix; initial file and dynamic-symbol inspection preceded PREPARED. LLVM17, readelf2.44, Python3; qemu-arm not found. No new Actions, device operation or proprietary execution.

## Direct symbol-provider matrix, not a runtime link test

Read-only retained sq.py traversal of exact BIT17, 2725 nondirectory paths. Extracted five actual regular files:
- /lib/ld-2.12.2.so, 122192 bytes, SHA256 8724f39e1a583018ee0c209319016290cb5b499df30552a44259d610a59574ef
- /lib/libc-2.12.2.so, 1205804, 55907c050f289cef6389298b63cd0e91858e301758079d7e79ab222df7041144
- /lib/libm-2.12.2.so, 616200, 3a9aa768f4eb3bb4888a8330fb86ccf42fac04a29dd2e3cec41f3147cb6f54ba
- /lib/libgcc_s.so.1, 44896, 97a4fa622adaae2906a02cdafa331ac6317e15664885ddc97d953c7f31bab1ee
- /lib/libstdc++.so.6.0.14, 1172092, 0f33a25c72d2fea87e23c79115172eb8a8d39fe5f4a7a99c454ab15700bc27cf

Actual SquashFS symlink targets confirm ld-linux.so.3 -> ld-2.12.2.so, libc.so.6 -> libc-2.12.2.so, libm.so.6 -> libm-2.12.2.so, libstdc++.so.6 -> libstdc++.so.6.0.14. SONAMEs and direct dependencies confirmed by readelf -Wd. The four DT_NEEDED entries of FunctionService are libstdc++, libm, libgcc_s and libc; libX2 and bdpprog are not its direct DT_NEEDED entries. Actual bdpprog DT_NEEDED includes libX2.so. libstdc++ needs libm/libc/ld/libgcc_s, libgcc_s needs libc, libc needs ld, libm needs ld/libc.

Local original bounded script direct_abi_matrix.py (ephemeral SHA256 d98c18a0727384909e6ce8b761501f067d2f04c4d6f1d581a3d7b8fa8bcbb610, git hash-object ba13788bc2523053a9b64893a0aaeb21c110ab7b, not uploaded) parsed readelf -W --dyn-syms output for FunctionService and these seven candidate providers. Excludes index0; accepts defined GLOBAL/WEAK with DEFAULT/PROTECTED visibility and exact symbol name/version (normalizes @@ vs @ only for versioned imports; for unversioned imports also permits matching default version). Not a complete ELF loader or symbol-preemption algorithm. GNU readelf warned on local symbol indices1/2 relative to sh_info in bdpprog output; all relevant imports and matches parsed. Executed assertions for exact 53 imports, 50 GLOBAL/3 WEAK and full distribution; PASS. Counts:
| Provider | GLOBAL | WEAK |
|---|---:|---:|
| libX2.so | 27 | 0 |
| bdpprog | 3 | 0 |
| libc-2.12.2.so | 6 | 1 |
| libstdc++.so.6.0.14 | 11 | 0 |
| libgcc_s.so.1 | 2 | 0 |
| libm/ld | 0 | 0 |
| no match in seven candidates | 1 | 2 |

49/50 strong and 50/53 total names match exactly one of the seven scoped providers. Missing weak names __gmon_start__ and _Jv_RegisterClasses; weak __cxa_finalize@GLIBC_2.4 matches libc. Remaining strong gap _ZN17FuncServFuncTransD1Ev is the previously identified destructor, only a PLT import; earlier standalone-ELF screen still not universal provider absence. No forced definition or stub. 47 R_ARM_JUMP_SLOT, 5 R_ARM_ABS32, 3 R_ARM_GLOB_DAT (other relocation types not counted here). Three concrete unversioned GLOBAL imports match actual bdpprog dynsym functions SetDestIsHdmiRepeaterFeatured 0x7cb8dc, SetDestGetUsbLocationType 0x7cba34, SetDestIsExternalInputSkipFeatured 0x7cb278; these are native feature/config queries, not admission entry points. This corroborates the prior external host boundary with actual ELF evidence. Direct name/version availability does not establish actual runtime resolution, correct type/object ABI, initialization, transitive closure, exception behavior or valid request authority.

## Constructive feasibility review

- A01 explicit native extension remains preferred if a legitimate origin-aware interface can be demonstrated. Preserve actual native serialized arbitration, physical-command replies, current ownership and manual priority, same-app source/input behavior. No supported entry in prior bounded source/ELF/network screens.
- A02 original app remains independently valuable. Own identity, native registration/class/lifecycle and effective same-app transition are separate missing prerequisites; the direct FunctionService import matrix does not resolve them.
- Reverse-derived original full service reimplementation is currently high risk: the direct symbol gap is only one of multiple unknowns, and constructor/destructor, versioned C++ ABI, callbacks and feature variants require behavioral equivalence. No basis to replace original service merely because 49/50 strong names match.
- Narrow native service change is an alternative architecture review track, not a selected patch or authorized modification: would minimize replacement scope, but requires evidence of a specific origin-aware insertion point, preserved native state transitions/ABI and all original physical-command branches, demonstrable serialization and isolated test/recovery design. No arbitrary private calls, injected identity, raw setter, parallel source manager or unconditional HOME. Explicit operator review before actually changing stock service, separate physical authorization remains.
- Practical recommendation: bounded offline design of a minimal origin-aware contract and evidence obligations for the existing service, only if distinct from previous models; don't repeat ancillary host tests or generic scans. If no feasible insertion point emerges, present the actual blocker and alternative scope to operator. A generic ARM guest won't resolve origin authority, and a physical trial without legitimate entry is not justified. Preserve existing validated receiver and B03 host evidence. D-033 deeper kernel deferred.

No new firmware/code modification of stock modules, CI, target action, PCM or runtime verdict. B2-A/B2-B OPEN, C BLOCKED, 0261 reserved, 0260 intact. All16 routes and D-001–033 retained.
