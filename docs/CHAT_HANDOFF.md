# Frank — single live resume cursor

**2026-12-04 — IN PROGRESS: Linux 2.6.35 ARMv6 boot/ABI PASS, controlled guest exit pending; Classic RSA PASS.** Offline engineering released under D-028; physical actions separately gated. See [START_HERE](../START_HERE.md), [working agreement](WORKING_AGREEMENT.md), [continuity standard](PROJECT_CONTINUITY_STANDARD.md), [canonical state](CANONICAL_STATE.md) and [decisions](airplay/DECISIONS.md). Prior 66k-character cursor preserved in full at [immutable main a0ec341018](https://github.com/Allukardh/FrankenSony-Build-Lab/blob/a0ec3410184a2ef4bfd87ffce6f61edf5dfb3194/docs/CHAT_HANDOFF.md); historical causal evidence remains in FRANK_CONTINUITY_LOG and worklogs.

## Verified resume receipt
- Main a0ec3410184a2ef4bfd87ffce6f61edf5dfb3194; historical branch refs unchanged: frank/0260-physical-pass 54a176d58aaae9620d4168978e920fb995a81617, frank/0261-corrective-offline-pass 8ab1e7dfd1bcc5b7f1e09d8b49fdcfdee8ee204d (historical corrected-0260 documentation, NOT deployable 0261).
- Read current instructions, canonical state, live cursor, roadmap and native-origin/observation worklogs; actual test source, CI #13 and exact upstream rtsp.c cleanup references. No new device readback.
- CI #13 47252032182/job 144769952827 success at 6b2c42d5ffe443ecf14cc008f627da5f97d0c1c3; downloaded artifact 15801886624 397260 bytes, independent SHA256 f36ead01b93025df081f93dd8d182cc9933842443b71a3daf0d3285beaca87c3, CRC PASS. Both clients ANNOUNCE/SETUP/OPTIONS/TEARDOWN 200; other client refused; ports 6001–6003 allocated/released twice; zero PCM; previous independent wire and Avahi recovery regressions PASS. Reported binary 8370960 bytes SHA256 bb28c859694a3f41388cfc9f9cd656b8349a2c88aac83db3b658776f222e2880, binary not included/rehashed.
- Receiver candidate: exact Shairport 5.6.3 pin 7ce90d89529dd760488f20592a7cbff626672f6c + scoped Avahi NULL group patch (CI #9 fault and #10/#11 deferral regression); FFmpeg 9.1, modern core Mbed TLS 4.3.0, Avahi 0.9-rc5, static ARMv6. D-027 no interruption/60s/10s, statistics enabled. D-029 prefer newest released components, no unproved downgrade. No RECORD, RTP audio or deployment.
- CI #14 47329602373/job 145029540758 SUCCESS at 0e8b78c1c74ae511dedac8c95059b51b557665a2. Artifact 15838677564 SHA256 71a539cc61d6177955c49a10afe59006b756079b279a78b5a5e1e80463243038 independently verified, CRC PASS. Five zero-PCM control cycles, clean TEARDOWN and FIN/RST release with new admission. [Detailed evidence](worklog/2026-12-04-runtime-fin-rst-pass.md).
- CI #15 PASS; [RSA checkpoint](worklog/2026-12-04-runtime-rsa-pass-linux2635-guest-prepared.md). Guest #6 47338708467 actually booted Linux 2.6.35-frank-lab armv6l and passed raw ENOSYS/libc/child-status checks. Overall red due to board reboot halt after PASS. Current host-only controlled exit candidate 5f4402def71ace0c65cf433c67e8976e19d16ed8; [verified evidence](worklog/2026-12-04-linux2635-armv6-abi-pass-controlled-exit.md). Confirm CI green, then integrated receiver on legacy guest. No PCM, deployment or physical action.

## Independent critical path — native B2
- Accepted corrected 0260 ZIP SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb; Drive recovery verified [backup evidence](worklog/2026-12-03-0260-drive-backup-confirmed-and-runtime-option-fix.md). Gate A PASS, B1 observable lifecycle/UI scoped PASS; lower cleanup pending. B2-A/B2-B OPEN; Gate C BLOCKED.
- B2-A new [native interface/loop evidence](worklog/2026-12-04-b2-native-interface-loop-ownership.md) identifies XMB ASM dependency and actual FunctionService registered loop dispatch, message handler initialization and thread-ID comparison. Next trace the initialized framework message implementation and a legitimate existing software-origin producer, with admission/completion distinction; [native request origin](worklog/2026-12-03-b2-native-request-origin-context.md), [observation contract](worklog/2026-12-03-b2-resume-observation-contract.md). XMB demander is runtime context, not spoofable identity; request admission is not completion. Need distinct already-active player branch and rollback. Required physical agreement UI AUDIO + VFD AUDIO + FUNCTION_OF_SYSCON 0x09, normal HOME/FUNCTION preserved. Do not repeat closed target-only func_switch 9 or playback-only SW20, fabricate native requester, use synthetic keys or direct state writes.
- B2-B native HOME cleanup request traced but completion/resource release unproved; CLI party_stop is not HOME. Manual override wins, stale owner cannot reclaim or request HOME. No physical switch, PCM, flashing or hardware steps authorized by this cursor.
- Classic cryptographic control passed; actual legacy kernel receiver compatibility and resource/privilege qualification remain independent evidence debts. Sony native integration remains critical; no CI PASS substitutes physical gate closure.



## 2026-12-04 — RSA control PASS; Linux 2.6.35 ARMv6 guest prepared

[Evidence and limitations](worklog/2026-12-04-runtime-rsa-pass-linux2635-guest-prepared.md): CI #15 47330753243/job 145033462195 SUCCESS at b169109a74ce7159e1f5f8cc2939d4d0aa6721da, artifact 15839832873 SHA256 e77aff6b713df7cb9cd958ae191020e821a5dcc606efb5bce98450f5c4539423 independently verified, ZIP CRC PASS. RSA challenge exact payload, invalid 15-byte key rejected RTSP 456, valid 16-byte key negotiation, UDP release and four zero PCM counters. No encrypted media or sender authentication acceptance. New independent guest workflow 40a9764a5b8a1161f0d9c11de3fd9797d5d73a92 builds upstream 2.6.35 for ARM11 MPCore using archived GCC4.9.4 for kernel only and unchanged modern Zig userspace ABI diagnostic. CI pending; no local boot or full receiver on legacy guest yet, no exact Sony SoC/device proof. B2 open, C blocked.


## 2026-12-04 — Linux 2.6.35 guest host compiler ABI correction

[Evidence](worklog/2026-12-04-linux2635-guest-host-mpfr-fix.md): guest #1 47331734753/job 145036816229 FAILED at first target object because cc1 requires missing libmpfr.so.4. Exact kernel source and all config checks passed; no boot attempted. Artifact 15839388855 independently SHA256 1cf2acbb8db93281041d92a5d3c368e1caf3486b8683312ea3300758442b7aaa, ZIP CRC PASS. Scoped fix 511baa07d6961855e2ac2389ba1190af743f5eab adds genuine MPFR 3.1.6 ABI4 in private host prefix, pinned digest, make check, ldd and ARM compile preflight, historical GCC archive hash pinned. No changes to kernel/source/config or receiver dependencies; no local execution. B2 open, C blocked.


## 2026-12-04 — historical compiler ABI PASS; timeconst compatibility correction

[Evidence](worklog/2026-12-04-linux2635-timeconst-host-fix.md): guest #2 47332673255/job 145040024471 failed at timeconst.pl:373 after host MPFR tests (159 PASS, 1 SKIP, 0 FAIL/ERROR), cc1 dependency and actual ARM compile preflight PASS. Artifact 15840306224 independently SHA256 84deab28f35e65257cc19badfefd9a96ac6992ec27d7fba8eac0afe6a15f16b0, CRC PASS. Exact upstream 63a3f603413ffe82ad775f2d62a5afff87fd94a0 host generator fix applied by workflow 65afd6f09f9c37f0dda8642efa64cd27670d2fba with preimage/diff checks and canned/noncanned generation preflight. No kernel runtime changes, no local boot, no receiver or physical qualification. CI pending; B2 open, C blocked.


## 2026-12-04 — Linux 2.6.35 build PASS; early boot diagnostic prepared

[Evidence](worklog/2026-12-04-linux2635-build-pass-boot-diagnostic.md): guest #3 47333303195/job 145042200588 completed kernel zImage, static ARMv6 init/probe and initramfs; boot stopped after decompressor, timeout124. Artifact 15840318092 independently SHA256 b2c862d8d3d7dc79261aec9fc1889060159025c697ca76f792b5cc9709b0e8e9, CRC PASS. New diagnostic workflow 1a6c09a2d4bd5250859ca4334333a6bf6635d0cf adds early printk, public symbol map and bounded read-only CPU register samples. Actual boot failure cause and guest ABI remain unproved, no change to receiver or physical device. B2 open C blocked.


## 2026-12-04 — RealView RAM map discrepancy; correction prepared

[Evidence](worklog/2026-12-04-linux2635-realview-ram-contract-fix.md): guest #4 47334720215/job 145047068812 build PASS, early printk first Oops cache_alloc_refill+0x13c NULL+4, kernel assumes 256MB but QEMU supplies 128MB; subsequent Oops-handler alignment faults, QMP abort mode PC ffff000c. Artifact 15841108108 independent SHA256 5315fb52c9acdb646c38ca8837800d2fbe6dac6a73434d81d64282e2eace0276, CRC PASS. Verified upstream RealView fixed bank and QEMU mapping; candidate c85bd2f357f65bc48b238acbbfc1fb9b82bc1816 aligns RAM 256MiB, labels diagnostic kernel 2.6.35-frank-lab and retains all acceptance assertions plus Oops rejection. Primary cause hypothesis pending CI; secondary fault not suppressed. No Sony or receiver changes, no resource qualification. B2 open C blocked.


## 2026-12-04 — RealView RAM correction advances boot; revision B IRQ fix prepared

[Evidence](worklog/2026-12-04-linux2635-realview-revb-irq-fix.md): guest #5 47335971974/job 145051302258 build PASS, 256MiB RAM removes allocator Oops, now stalls calibrate_delay+0x8c, QMP svc32. Artifact 15841123523 independently SHA256 9c971bd9e41c77dc8e58b7d93defeb3076d5ae49a2f802e4728715c0916a3706, CRC PASS. Exact Linux board-eb.h and QEMU 8.2.2 source establish previous non-REVB GIC mapping mismatch; candidate 040af7f7b652aadbcb19050b4add86512185cd6d enables REVB with assertion, no lpj bypass. Actual boot/ABI pending; receiver unchanged, B2 open C blocked.


## 2026-12-04 — real Linux 2.6.35 ARMv6 ABI PASS; controlled exit prepared

[Evidence](worklog/2026-12-04-linux2635-armv6-abi-pass-controlled-exit.md): guest #6 47338708467/job 145060642016 completed boot, ARMv6 uname, raw clock64 ENOSYS, representative libc checks and child status zero/PASS; overall CI failed only after RealView restart failed and halted (timeout124). Artifact 15842596760 independently SHA256 4d150c8361c2b465cec30431dee134312978cd2235e3f38e78d966ceb3848f83 CRC PASS. Host-only correction 5f4402def71ace0c65cf433c67e8976e19d16ed8 requires positive terminal markers, no errors, acknowledged QMP quit and clean host exit. Local archived-console predicate positive/negative tests PASS; QMP runtime CI pending. Not integrated receiver or Sony device qualification. B2 open, C blocked.


## PREPARED — 2026-12-04 — integrated receiver legacy guest version qualification

Base d810534f6b0c89e4719804da8c70afdf7ec486ae. Guest #7 run 47341369364/job 145069783456 SUCCESS all steps; downloaded artifact 15847010182, 175234 bytes SHA256 f6305d7c4551c87a9d5f9337ab6b727b2883d00a302f7702888ec7ed35d39b72 independent match, CRC PASS. Real 2.6.35-frank-lab armv6l, ENOSYS clock64, libc PASS, child 0, terminal halt and acknowledged QMP exit 0. zImage reported SHA256 6678001bcfd0a674a8d45422336e1a128eff9178b608b0b9f458848de836b13f, binary not in artifact. Next staged test: extend integrated qualification after existing control regressions with same validated reference kernel build and initramfs/supervisor blocks, separate evidence directory, copy same built receiver into guest and require exact version plus child status 0 before terminal PASS. No daemon startup, NIC, RECORD/RTP/PCM; scope version-only native execution. Duplicate proven kernel steps deliberately for this bounded qualification, no refactor of passing standalone workflow. B2 open C blocked.
