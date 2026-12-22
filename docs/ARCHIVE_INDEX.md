# Frank raw archive index

GitHub `main` is the operational/canonical state. Raw chats, Cherry/DeepSeek material and archived workspaces remain in Google Drive as historical evidence and continuity backup. Do not promote a raw conclusion directly; re-read, verify against current canonical state, then document the validated result in GitHub.

## Drive root / exchange

```text
Frank root folder ID  1hFz4gZWiFizj-qoQZITY3H0sZVI5k-4P
00_TRANSFER           1d2cpjjBvKBvQcR6ujuwWVc5paUTMW5Zn
TO_CHATGPT             1eYxW3UJw7FXqqxL9wudVYClDtoOY3QVt
FROM_CHATGPT           1ZzvscXnPJH7--n28bs9WgkJgTrj164-x
```

## ChatGPT conversation archives

Folder: `Frank AI Bridge/01_ARCHIVE/CONVERSATIONS/ChatGPT/`

```text
Reversa Frank 03.md  1X2o7Qqc7udOQXO9qaRsF3B7fd9v5v6jg
Reversa Frank 04.md  1zKITkLPNCJWNkjCTlN8gMvlrakXzOdhf
Reversa Frank 05.md  1BlrnPPHUT-Jx4RlWxHAl-lDqHytZpPS0
Reversa Frank 06.md  1fwjJ3Oya2gFsPw-Sq-fmfz279NI07LuS
Reversa Frank 07.md  10LRV069YBdsNrjQizT3yZFJqh7rRuc7m
Reversa Frank 08.md  11kbeTGi-UUL7YuiZh1A_8slYHj5bmxHH
```

`Reversa Frank 08.md` contains the raw bridge from the 0259 service-CLI/`log_stop` investigation through the 0260 `usb_print`/FRANK_OMNI design. Its validated final outcome is superseded by `docs/worklog/2026-09-14-m16r0260-final-offline-pass.md`; the raw chat remains historical evidence, not live authority.

## Cherry / DeepSeek raw archive

Historical workspace:

```text
Frank AI Bridge/01_ARCHIVE/LEGACY_WORKSPACE/CHERRY_LIVE/
```

Database evidence:

```text
CHERRY_LIVE/Data/cherrystudio.sqlite
Drive ID 1T0PlmsyoZzUljl6qfRV05bHrnEUfdbyE

01_ARCHIVE/CHERRY_DATABASE/SNAPSHOTS/cherrystudio_snapshot_2026-09-11.sqlite
Drive ID 1z0SGG90gCZIXgY5DexgzuP6K5H6t7aCo

Frank session ID ba450eaf-bb63-4878-b41b-eec736737d98
```

## Continuity policy

1. `docs/CHAT_HANDOFF.md` records the exact restart point; `docs/CANONICAL_STATE.md` records accepted truth.
2. `docs/worklog/` records meaningful checkpoints and physical gates.
3. Reverse/build evidence lives beside the relevant code/probe.
4. Full chat exports are secondary sources for nuance/forensics only.

## Reversa Frank 09 — supplied 2026-12-03

Private original attachment `2026-09-13_reversa-frank-09.zip`, SHA256 f95fbf31497aab9d1575c6995930e8b42ebc78216764709f510887fb45c789c7, all manifest-listed members verified. Contains three conversation trajectories, original Gate A/B1/B2 captures, stock ELF copies and nested historical material. Keep original externally; [sanitized source/decision index](worklog/2026-12-03-reversa-frank-09-reconciliation.md) records actual review scope and evidence, not a new live cursor. No archive export required for ordinary resume.

## Native X2 archive recovery

Archived Cherry fw folder ID 1_gRIQsnHHPNzQ-xAYm_Sj_uXzXhnDj5s. Original rootfs stores folders named after files; fetch their children. Rootfs_v2 historical, not accepted 0260. See [component identities](worklog/2026-12-03-gateB2-native-functionservice-state-machine.md).

## 2026-12-03 — accepted firmware recovery

[Accepted 0260 binary recovery](worklog/2026-12-03-accepted-0260-binary-recovery.md): both original ZIPs supplied by operator. Suffix _2 is exact corrected physical PASS; unsuffixed is exact superseded physical FAIL. ZIP CRC, all accepted member hashes, inner 4.bin/rootfs/kernel/bdpprog verified locally. All four native X2 components used in prior reverse match accepted firmware byte-for-byte. Accepted and failed bdpprog differ in 12 actual bytes confined to documented 32-byte correction region; stock vs accepted differs in 151 bytes in 41 contiguous runs. No device actions.

## 2026-12-03 — retrospective audit hold

[Retrospective audit — first evidence-backed report](worklog/2026-12-03-retrospective-baseline-and-post-0260-audit.md): engineering AUDIT HOLD remains active at pre-audit 099f25e63230266be91c89046a733cf64bb3037e. Recovered exact archived Sony 0257; compared complete decoded partition payloads and rootfs content/metadata with exact accepted 0260. Only documented kernel/rootfs changes found; 151 executable byte differences all within documented footprints. Four X2 modules and 28 selected native function bodies unchanged. Historical physical acceptance retained within scope, not general stability certification. 0260 audit ACL matrix is a model self-check, not independent execution of both machine-code paths. 0258/0259 package bytes and exhaustive raw historical/tool review still pending; no new device actions or gate promotion.

## 2026-12-03 — consolidated audit disposition (hold remains)

[Consolidated retrospective disposition and session defaults](worklog/2026-12-03-audit-consolidated-disposition-and-session-defaults.md): operator delegated coherent concurrency/default selection and reaffirmed native Sony standby. Initial 5.6.3 target configuration: allow_session_interruption=no, session_timeout=60, active_state_timeout=10.0; statistics=yes during qualification. These are upstream defaults except diagnostic statistics; no runtime file changed. Clean end is not a 60-second wait; active grace is not HOME authorization; optional bounded handover grace requires measured need, not a standby timer. Corrected live ZIP filename to exact recovered _2 (hash authoritative), scoped B1 claims, target-version and hold navigation. Main tree before this commit differs from frozen cursor in 19 Markdown paths, zero non-Markdown paths. Topical retrospective review complete within reviewed scope, exhaustive provenance/target/physical evidence still open. No demonstrated reason to replace accepted 0260. AUDIT HOLD persists until explicit operator release.

## 2026-12-03 — remaining provenance and package verification (hold remains)

[Remaining provenance and envelope verification](worklog/2026-12-03-audit-remaining-provenance-and-envelope-verification.md): locally rehashed five available ZIPs, CRC all members PASS; accepted 0260 four member identities verified, six Sony BIN/ID pairs across stock/failed/accepted passed version/size/raw XOR. Archive 09 all 37 manifest entries verified. Drive transfer records are rejected 0258 r2, not accepted r3. Legacy Drive 0259/0260 names explicitly ruled out by different sizes and provider checksums. GitHub Actions artifacts API total 0 and releases empty; title searches did not recover accepted intermediate packages or TEST6.1/raw audio captures. Permanent Drive backup of exact accepted ZIP still not confirmed; available connector upload requires a connector file reference, not local attachment path. Missing evidence remains explicitly open, no manufactured replacement. Main engineering chain review retained, no reason to reflash; no device action. AUDIT HOLD continues pending operator release.

## 2026-12-03 — retrospective audit closed by operator (D-028)

Operator explicitly closed retrospective audit on 2026-12-03, accepted missing historical packages as non-blocking and released offline engineering for due corrections followed by continuation. Preserve corrected 0260; no reflash. Earlier audit records are historical, not active holds. Remaining acceptance obligations are prospective gates, not a reopened retrospective audit. See [closure and corrective acceptance ledger](worklog/2026-12-03-audit-closure-and-corrective-acceptance.md).


## 2026-12-03 — Verified 0260 Drive backup and runtime startup correction

[Evidence](worklog/2026-12-03-0260-drive-backup-confirmed-and-runtime-option-fix.md): Operator placed canonical firmware in Frank AI Bridge root (folder 1hFz4gZWiFizj-qoQZITY3H0sZVI5k-4P), Drive file 1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr, named UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip (without _2). Downloaded full 107024599 bytes and locally computed SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb and MD5 223c624b712546838bfcd8bc58fad4a2, all ZIP member CRC checks pass. Exact accepted corrected 0260 identity independently confirmed; filename differs but hash authoritative, not superseded failed unsuffixed package. No device readback or flash. Backup recovery from Drive confirmed; keep original file unchanged. CI manual run 47240859558 at 1bdb1c42a910d2ce6d59e25852ecb2c29eb8e88b in progress at last check; delayed original push run 47240989471/job 144732203850 at ba39bf3c9a201e9f32d145132fc4377b68c6cfbf failed in runtime startup after integrated build. Downloaded artifact 15790959751 365307 bytes, locally verified SHA256 47232c036bb424b0461f2bd30998d7618268fa20b45f563e3e1f7c062c8a31ad and CRCs. runtime-avahi.log: unrecognized option no-chroot; configure output Enable chroot(): no; upstream pinned main.c registers option only under ENABLE_CHROOT. Corrected script at 1f5f48742b4fd63896b858ec33160733b4940033 removes only unavailable launch option and asserts configured chroot=no; exact readback/inverse comparison. No versions or isolation gates changed, no physical action. Retry CI not yet confirmed. No deployment acceptance, B2 remains open.

## 2026-12-22 — branch archive cleanup (operator approved)

Old working branches from the ChatGPT chat transitions were consolidated. Content already in `main` was removed with no tag (the commits stay reachable through `main` history). Branches whose tip was **not** an ancestor of `main` were preserved as immutable annotated tags before deletion:

```text
archive/frank-0260-canonical-promotion      20d26e5a8c00ae004e2c6ee96b38d31ea905b729
archive/frank-0260-corrective-offline-pass  480ad9ad35927d404b41857081ac24faf628c152
archive/frank-0260-final-offline-pass       371385bfa3f8c1892cf0f4e6020e9ac163e5e392
archive/frank-0260-physical-pass            54a176d58aaae9620d4168978e920fb995a81617
archive/frank-ci-parallel-pilot             0a23d7b9a455d84c3e72b0a77b57480de99bf8b1
archive/frank-legacy-independent-wire       7a181d9826ca78f6329b041ac490385d3d804759
archive/frank-legacy-resource-privilege     282944276e28b36168863bb5e8381ef826fc0cc5
archive/frank-legacy-rsa-qualification      11d60619adeb07f766ea0c1ccd3debd1ad3ca34a
```

Removed without a tag (already ancestors of `main`): `frank/0260-offline-pass`, `frank/0261-corrective-offline-pass`, `frank/promote-legacy-rsa`, `frank/promote-legacy-wire`, `frank/promote-legacy-resources`, `ci/parallel-integrated-qualification`, `lab/legacy-avahi-recovery-20261204`.

Remaining remote refs: `main`, `agent/deepseek-frank-continuation-2026-12-22`, the eight `archive/*` tags, and GitHub pull refs for the four closed PRs (#1–#4, September 2026). Nothing was lost; only organisation changed.
