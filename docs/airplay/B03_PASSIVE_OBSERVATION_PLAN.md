# B03 — bounded passive observation supplement

**Status: OFFLINE PLAN / NOT AUTHORIZED / NOT EXECUTED.** This is a proposed evidence collection plan, not a command to run now, a new firmware artifact, or a reopening of B1. B2-A/B2-B remain OPEN; Gate C BLOCKED. Separate operator authorization and target preflight required before any physical observation. No change to M16.R.0260; 0261 reserved.

## 1. Scope and trusted basis

- Exact accepted corrected 0260: package SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb; running executable candidate /usr/local/bin/bdpprog size25946932 SHA256 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186, newly derived file MD5 4bfd85b7f649baa80e530af4610bac76. MD5 is a practical accidental-version mismatch discriminator, not cryptographic attestation. Verify version, accepted package provenance, actual running executable association and boot; do not substitute 0259's MD5 or trust version text alone.
- [B1 accepted lifecycle](../worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md): ordinary zero-PCM listener entry and stop on AUDIO, UI appears/disappears, registry stays9. B1 remains closed. Withdrawn capture remains excluded. New B03 question is task identity/retirement and independent resource evidence, not whether B1 passes.
- [Host capture](../worklog/2026-12-10-b2b-passive-proc-capture-host-lifecycle.md) and [identity oracle](../worklog/2026-12-10-b2b-task-retirement-oracle-and-legacy-loader-identity.md): 16/16 host tests plus five controlled child samples, not target collector qualification. Actual AudioIn kernel comm must be discovered, not copied from fixture.
- [Driver lifetime](../worklog/2026-12-07-b2b-driver-restart-and-scc-close-result-boundary.md): stop return and flags can precede task exit; no demonstrated production join. Native HOME can initiate lower retirement, so distinguish pre-HOME delivery quiescence from post-HOME cleanup.
- Prior Gate A [proc-mem closure](../worklog/2026-09-14-gateA-v5-procmem-closed-native-registry-pivot.md) remains binding. No /proc/PID/mem, ptrace, /dev/mem, /proc/kcore, injection or writes. Reading /proc/PID/stat for identity is a different, not yet physically qualified surface.

## 2. Stage P0 — separately authorized access-only preflight

No PARTY action, source transition, sample-rate change, HOME, new daemon, upload/install or reset in P0. Use only the already-established local maintenance access, not an Internet-exposed service. Historical accepted access: [0259 persistent root/CLI](../worklog/2026-09-13-m16r0259-reset-proof-physical-acceptance.md); [0260 corrected acceptance](../worklog/2026-09-14-m16r0260-physical-acceptance.md); [0260 CLI tree](../worklog/2026-09-14-gateB1-omni-cli-tree-preflight.md). Current access and exact firmware still need verification; no credentials copied into this plan.

| Check | Proposed read-only evidence | Acceptance / stop |
|---|---|---|
| P0.1 Identity | Version, accepted package provenance, existing process listing, actual executable association, md5sum of running executable if readable | Single identified bdpprog, expected corrected image identity, no mismatch; if running file association cannot be established, inconclusive |
| P0.2 Boot context | Read /proc/sys/kernel/random/boot_id and /proc/uptime using existing shell/cat | Valid stable boot UUID and coherent uptime; if unavailable, stop rather than invent alternate boot token |
| P0.3 Proc visibility | Confirm procfs mount/view and read permission, inspect numeric /proc entries and /proc/PID/stat for known bdpprog and visible kernel tasks | Positive known identities; establish relevant kernel task visibility rather than assuming root or ps output means completeness |
| P0.4 Capture transport | Existing maintenance shell and separate Sony CLI/UI observation, raw host transcript with command/output boundaries, monotonic host observation intervals | Lossless bounded capture, errors preserved; no installation and no shell/CLI session mix-up |
| P0.5 Source context | Existing UI, VFD, native registry read FUNCTION_OF_SYSCON if authorized in established diagnostic session | Record actual value, no command to switch sources; silent output unknown, not zero |
| P0.6 Baseline | Record present kernel task names/identities, visible PARTY state, known source and whether any listener is already active | No claim of absence from truncated ps, missing line or failed read; do not disturb an existing session |

Static inventory in [this batch](../worklog/2026-12-11-b2b-passive-observation-preflight-and-target-tools.md) confirms packaged sh/cat/ls/grep/uname/awk/md5sum and standalone ps. It does not prove runtime proc features, option syntax, current access, exact comm, PID visibility, readlink or SHA256 command availability. Do not require target Python. Candidate primitive reads include cat of boot_id/uptime and the known PID's stat; use existing shell only after access is authorized. Do not execute a broad proc dump in this preflight. The root listing and the registry CLI are distinct interfaces. The known registry read syntax is setreg_rw r FUNCTION_OF_SYSCON; temporary log_stop/log_stop_fn affects runtime diagnostics, not strictly passive, and must be separately permitted, paired and restored. Do not enable it just to obtain silent get_party_state. No changes to logging in P0 absent that approval.

A feasible capture design uses a single existing shell session and bounded enumerations of numeric /proc directories, with raw stat observations transferred to host for parsing. A shell-builtin read/glob implementation may reduce collector-created processes; exact BusyBox builtin syntax/behavior has not been executed on target. External cat/ps invocations themselves create tasks and may invalidate equality of entire PID sets. Do not silently drop unstable PIDs or weaken the host oracle to force a pass. If complete consistent capture cannot be obtained within one planned attempt, stop and redesign offline. Do not install a new collector or assume stat/boot_id availability merely because Linux is present.

## 3. Stage P1 — HELD pending native exit readiness, P0 and separate lifecycle authorization

**2026-12-11 correction:** [historical NOT.USE/ownership evidence](../worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md) and [dual-route/exit guard](../worklog/2026-12-11-dual-native-acquisition-qualification-and-b03-exit-guard.md) supersede the earlier ordinary B1 stop stimulus as a default. Before P1, qualify a specific native lifecycle/exit plan that preserves normal controls. Do not repeat isolated CLI party_stop or use SW20 as recovery. P0 alone is not P1 readiness. No physical approval or execution.

No actual P1 command sequence authorized here. Reuse only an appropriately qualified native zero-PCM lifecycle and native exit under a separately approved scope, with verified AUDIO and no other sender or competing activity. B1 is historical context, not a sufficient exit plan. Do not perform failed B2-A routes. Capture one bounded stop/restart observation sequence (five samples; a baseline from P0 is separate). The existing CLI start/stop has side effects; only the collection is passive. Sample phases must come from independent contemporaneous observations rather than being assigned from task names. Record UI, VFD, registry, native media/engine evidence and transport corroboration wherever actually observable; no new raw RM/IOCTL, unqualified diagnostic, global logger, socket manipulation or artificial failure.

| Sample | Native phase | Task evidence | Independent context |
|---|---|---|---|
| A | Known native PARTY active | One positively associated kernel task, PID/starttime and actual comm | UI PARTY presentation, AUDIO/VFD/registry agreement, zero PCM, no conflicting ownership |
| B | After legitimate qualified native session exit | Complete consistent view, no matching candidate, direct old PID absence | PARTY presentation gone; record actual UI/HOME, VFD and source (HOME may retain AUDIO9), normal controls |
| C | Second distinct retirement observation | Same boot, consistent absence and direct old PID absence | Still retired native PARTY, no intervening source change |
| D | Separately authorized native restart | New identity, newer starttime; direct old PID absent or reused consistently | Independently established restarted PARTY, zero PCM |
| E | Second restart observation | Same new identity and consistent old PID status | PARTY context remains coherent, controls normal |

Each capture requires two consistent enumeration/read passes, stable boot, monotonic non-overlapping capture intervals and direct old PID checks. The host reference's Capture.consistent is not Snapshot.complete; require independent visibility before interpretation. Distinguish PID reuse from same task. Name truncation is possible; positive identity and media association required. No arbitrary wait used as retirement proof, no timed loop/automatic retries. If the task is present before PARTY or remains after stop in AUDIO, this may be normal shared RCA/TV use or retained driver lifetime, not automatically a leak. Record actual context and mark this particular five-sample retirement discriminator not satisfied/inconclusive pending further native corroboration. Do not force it to disappear, kill it, or use HOME as a recovery step.

Finish only via the separately reviewed and authorized native exit plan and restore any temporary diagnostic mode used; if unexpected behavior, stop observations, preserve transcript, leave intervention to operator. Do not treat cleanup requests as guaranteed successful. No automatic fallback. Manual HOME observation is a different scope from P1: HOME may leave registry9 and initiate native cleanup. Do not infer B01 production request or full B2-B closure from P1.

## 4. Interpretation matrix

| Evidence | Scoped disposition |
|---|---|
| P0 not satisfied or incomplete reads/visibility | INCONCLUSIVE; no lifecycle authorization inferred |
| A-E consistent and independently PARTY-bound; no observed old identity after stop; fresh task on restart | B03 task-lifetime corroboration only; does not prove continuous absence, all resources freed, or production synchronization |
| Old task persists or RCA/TV is observed | Discriminator not satisfied; distinguish expected shared lifetime from leak using new evidence; no automatic restart or force |
| Duplicate/ambiguous candidates, boot change, PID race, missing source/registry, lost logs | INCONCLUSIVE / stop |
| Observed overlap of old and new positively bound tasks | Adverse lifetime evidence; preserve details, no repeat or forced recovery |
| Native UI/controls abnormal, unexpected source, crash/hang | Stop; record adverse physical observation; operator decides recovery |
| HOME visible, return code success, or task absent alone | Insufficient for full teardown or gate closure |

Record exact capture order and host monotonic intervals, device boot identifier locally, original raw outputs with status, independently observed media/source and ownership context, and any error or omitted field. Preserve original artifact SHA256 locally and publish only necessary sanitized evidence; no proprietary binaries, credential data, unnecessary full process/network lists or raw private identifiers in Git. Raw captures are evidence, not executable input. No live test of RCA audio or PCM under P0/P1. RCA restoration, native volume/effects and isolation remain final acceptance requirements.

## Host normalized ingest checkpoint (2026-12-11)

[Host ingest evidence](../worklog/2026-12-11-b03-normalized-capture-ingest-host-tests.md), original test module in diagnostics/offline: normalized JSON schema1 consistency checker, 8 new tests and 7 prior oracle tests PASS. Not a raw transcript normalizer or target collector. Cannot independently establish visibility, native media context, target identity, timestamp provenance or all-resource release. Capture normalization and cross-record review still pending. P0/P1 readiness unchanged.

## Host framed raw normalization checkpoint (2026-12-14)

[Evidence](../worklog/2026-12-14-frank15-b03-framed-raw-normalization.md): B03RAW1 proposed host adapter framing, deterministic canonical schema1 conversion and exact correspondence helper; 8 new and 15 previous tests PASS. One real local stat payload embedded in synthetic frames, not actual two-pass collection. No arbitrary shell transcript parsing, target adapter or physical evidence; actual directory absence and adapter status must be independently established, not inferred from stat failure. Existing batch guard not yet wired to helper. Raw transport, media phase, visibility and clock/target provenance review remain required. P0/P1 readiness unchanged.

## Host integration and local adapter checkpoint (2026-12-14)

[Evidence](../worklog/2026-12-14-frank15-b03-integrated-correspondence-local-adapter.md): existing batch guard now enforces canonical correspondence. Original local Linux adapter distinguishes directory ENOENT from missing stat/permission failures and preserves exact output bytes on success; one real local two-pass observation and controlled child test PASS. Combined 36/36 host tests PASS. Full five-phase batch synthetic. Not a Sony collector: target transport, precise errno, preservation of partial failed transcripts, visibility and independent context still unqualified; local reference raises on error. No automatic retries or physical authorization. P0/P1 unchanged.

## 5. Remaining gates

This plan can resolve a narrow B03 physical question but does not establish an executable A01/A02 acquisition interface, automatic HOME, current-generation ownership, callback drain, independent all-resource release or PCM safety. A01 preferred design remains blocked on legitimate accessible implementation seam; A02 own-context alternative remains unproved. D-030 all16 routes retained. Do not promote P0 or P1 to gate closure. Gate C remains blocked until B2-A and B2-B actually pass.
