# Frank 15 — accepted native inputs restored locally; passive source-trigger observation plan

2026-12-22. Base `main` 722bd4998d1df8c8b107e72c634e5720fa92d13b (2026-12-16 18:01:20 -0300, "docs: qualify native AMB resume tag producer scope"), 321 tracked files, clean tree at session start. Continuation branch `agent/deepseek-frank-continuation-2026-12-22` created from that exact commit. No commit to `main`, no merge, no force push. Short bounded offline batch; no CI, no target action, no stock change, no PCM.

## 1. Host reset and method deviation

- New workstation: no retained firmware, no system Python interpreter, and no LLVM, objdump, readelf or GNU binutils available. GitHub is reachable; the Drive package is not (see §2).
- CPython 3.12.16 provisioned through `uv`. ELF parsing and ARM decoding used `pyelftools` + `capstone` (CPython wheels) instead of the `libLLVM-19`/GNU readelf chain used in the previous rounds. Where the two overlap below, results are identical; the substitution is recorded as a method deviation, not a change of evidence class.
- Repository regression run on the affected host, unchanged sources: 56 PASS — `test_audioin_capture_batch` 8/8, `test_audioin_capture_ingest` 8/8, `test_audioin_proc_capture` 9/9, `test_audioin_retirement_evidence` 7/7, `test_pending_transition_acceptance` 10/10, `test_session_generation_acceptance` 10/10, `test_source_acceptance` 4/4.
- Four modules error for host-environment reasons only, none is a product regression and none is qualified as PASS: `test_audioin_local_raw_adapter.py` (`os.O_DIRECTORY` absent on Windows), `test_audioin_raw_normalization.py::test_live_host_stat_payload` (reads a `/proc` path), and the two build-only fixtures `test_native_rel_abi.py` / `test_native_rel_runtime_probe.py` (no C compiler on this host). They remain untested here, not green.

## 2. Exact accepted native inputs restored (member-level identity)

The canonical Drive package could not be fetched from this host: `drive.google.com/uc?export=download&id=1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr` redirects to the Google sign-in flow. **No full-ZIP rehash of `a1f7747b…` was therefore performed.** The four updater members were instead recovered from an operator-local copy of the 0260 UPDATE folder present on this workstation and hashed against the canonical member list in `CANONICAL_STATE.md` §1:

```text
\...\Desktop\UPDATE2\MSB16-FW.BIN      82810144  8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  MATCH
\...\Desktop\UPDATE2\MSB16-FW.ID            160  2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  MATCH
\...\Desktop\UPDATE2\MSB16-FW_MB.BIN    26424128  50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  MATCH
\...\Desktop\UPDATE2\MSB16-FW_MB.ID         160  c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  MATCH
```

A sibling folder (`UPDATE1`) carries a **different** main payload, `MSB16-FW.BIN` sha256 1f3da9152baa4c5df1736f8c6ebd8531e2625290dc79cb1b6c959a07cb8b5f84 (its `_MB` members are still canonical). It is recorded as a distinct, non-accepted payload and was not used. Absence of the ZIP container hash means member identity is established, ZIP-level CRC/order is not; do not upgrade this to a package rehash claim.

Decoding reproduced the documented container without modification, using the `SUBST` table and field layout from `patches/clean-baseline/build_clean_sony.py`:

```text
decoded outer length 82810144 == SIZE_OFF field     header consistent
decoded version      M16.R.0260
main XOR-u64         0xe933d723a7e10b7f              matches CANONICAL_STATE
tail entry           0x1c08f0 size 80972848 -> 4.bin
4.bin sha256         bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53  MATCH
4.bin BIT magic      0x4d27b40, 17 records
rootfs (id 17)       0x2c9950 size 77791232
rootfs sha256        5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755  MATCH
rootfs format        squashfs (hsqs), 3047 paths = 2725 non-directory (2667 files + 58 symlinks) + 322 directories
/usr/local/bin/bdpprog  25946932  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186  MATCH
```

X2 modules extracted and compared with the hashes recorded in the 2026-12-16 resume-tag ledger:

```text
libX2.so              4744648  a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b  MATCH
FunctionService.rel     92288  1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a  MATCH
PseudoInputPlayer.rel   59345  902f518d1518e368e12875965acdc015a09db071aabd0f869a18256bc5884550  MATCH
DlnaRenderer.rel        20375  0a08ad19770f1e246a94d33236c442b7729a4437861ad88fd550978fecdafd2e  MATCH
xParty.rel             182353  df7b5bf1fa38615b8f413a3966de1d10823e9bb44c3db12aef0584da3ecbe9a8  (extracted; not previously compared in that ledger)
```

No proprietary binary was written into Git; the analysis scratch copy stays outside the repository.

## 3. First local re-derivation — static anchor, not a new discovery

`FunctionServiceSM::DetectFunctionCommandWithFactor` (`_ZN17FunctionServiceSM31DetectFunctionCommandWithFactorE19XIF_FunctionCommand18XIF_FunctionFactor`) resolves from `.symtab` to 0x2f64, matching the 2026-12-16 ledger; `.text` base 0x1550. The branch table at 0x2fb0 has 67 entries for commands 1..67 (`sub r3, r6, #1` then `cmp r3, #0x42`):

```text
0x3118  n=9   commands 1,2,4,6,7,9,12,13,14     (direct admission / permission-check branch)
0x30bc  n=4   commands 64,65,66,67              (menu / queue branch)
0x3110  n=54  all remaining in-range commands   (default return)
```

Asserted programmatically in full; identical to the recorded partition. This is a revalidation of an existing fact against freshly restored inputs on a new host — **no new origin, no new interface and no change of conclusion**. TV(4), AUDIO(9) and BT(14) still share the same direct-command branch, subject to native policy; no external software-origin admission API is demonstrated by it.

## 4. Frontier disposition

The static frontier is unchanged from 2026-12-16. The bounded software-origin families already recorded (app-change producers, parameterized and plain resume, NFC/BT/CEC/HDMI callbacks, factor/command/state predicates, loader/PRML/scripting, special-data audio configuration, Gracenote startup, XMB-close reconciliation, common admission dispatch) are not reopened here, and no new distinct software-origin candidate is claimed. D-030 constructive alternative remains HELD; all 16 routes, D-001–033, B2-A/B2-B OPEN, Gate C BLOCKED, 0260 intact, 0261 reserved.

What the last two rounds named as the next material boundary is therefore the operative item: an authentic source-trigger comparison under ordinary use, or a distinct new software-origin candidate if one appears. That boundary has now been written down as a bounded, non-authorized plan:

```text
docs/airplay/A01_PASSIVE_SOURCE_TRIGGER_PLAN.md
```

The plan adds no new gate and authorizes nothing: it defines the discriminant (host software-origin request versus IFCON/syscon-originated command acknowledged by the host), the read-only observation surface, the phases driven by ordinary operator use, the interpretation matrix and the stop conditions. It respects the 2026-12-15 operator clarification (discovery stays primary, constructive alternative HELD) and the standing rule that physical steps are separately authorized and operator-executed.

## 5. Continuity note

Committed and published on `agent/deepseek-frank-continuation-2026-12-22` (evidence commit cdbc0f4, continuity/plan commit 92c2843), read back from the remote; remote `main` remains 722bd4998d1df8c8b107e72c634e5720fa92d13b and was not touched. No merge, no pull request, no force push.

No CI was triggered: the change is documentation plus a re-derivation, and no product code, firmware or acceptance criterion changed.

## 6. Reading coverage — whole repository

All 321 files tracked at base 722bd499 were examined; no file was unreadable or missing. Core normative documents were read directly by the continuation agent; the worklog corpus, the two large permanent records and the code/workflow surface were read exhaustively in bounded batches, each confirming per-file coverage.

- Direct: START_HERE, AGENTS, CHAT_HANDOFF, WORKING_AGREEMENT, PROJECT_CONTINUITY_STANDARD, GOVERNANCE, README, ROADMAP, CANONICAL_STATE, DECISIONS, NATIVE_ROUTES, B03 plan, POST_0261_EXTENSIBILITY, ARCHIVE_INDEX, per-area READMEs, and the four most recent 2026-12-16 worklogs.
- Worklogs (207 with worklog/README.md): 2026-09-12..09-15 (43), 2026-12-03 (41), 2026-12-04 (38), 2026-12-05 + 2026-12-07 (30), 2026-12-09..11 (32), 2026-12-14..16 (22).
- Permanent records: FRANK_CONTINUITY_LOG.md (1823 lines, 178 dated entries) and EVIDENCE_INDEX.md (896 lines).
- Code surface: .github/workflows (24), diagnostics (42), patches + runtime + diagnostics Python + HOST_CONTEXT_BRIDGE.md + HISTORY.md.

Two read-only observations that change no gate and no plan: CI artifacts labelled "not receiver or firmware" do carry the zImage, static ARM sysroots and the integrated receiver binary (mitigations present: one-day retention, overwrite, member and GITHUB_SHA/run-id validation), and no workflow carries provenance attestation. Diagnostic probes assume different firmware baselines — 0257 for clock-probe/default-fs, 0259 for function-status-probe, 0260 for cli-access — and two resolve identity dynamically; none is authorised for physical execution here.
