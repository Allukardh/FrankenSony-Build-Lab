# Frank evidence index

Resume via [START_HERE.md](../START_HERE.md) and [CHAT_HANDOFF.md](CHAT_HANDOFF.md).

This file maps current conclusions to canonical artifacts/evidence. `FRANK_CONTINUITY_LOG.md` preserves the chronological engineering context; it does not replace the detailed evidence indexed here.

## Current restart checkpoint

```text
docs/CHAT_HANDOFF.md
```

Permanent continuity history:

```text
docs/FRANK_CONTINUITY_LOG.md
```

Current state:

```text
accepted physical baseline: M16.R.0260 corrected replacement / PHYSICAL PASS
Gate A:                     PHYSICAL PASS / CLOSED
Gate B1:                    PHYSICAL PASS (scoped observable PARTY UI/lifecycle; lower cleanup unproved)
PARTY UI:                   STATIC + PHYSICAL PASS
Gate B2:                    ACTIVE — legitimate AUDIO requester / effective source / cleanup
Gate C:                     BLOCKED until Gate B2 closes
M16.R.0261:                 reserved for AirPlay integration
```

Closed B2-A routes:

```text
func_switch 9                PHYSICAL FAIL / CLOSED as real source switch
func_sw20_input_switch 5     PHYSICAL FAIL / CLOSED as real source switch
```

No new physical source-switch probe should be issued until the complete IFCON FunctionCommand/reply/FunctionStatus transaction is understood.

## Accepted M16.R.0260

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI_2.zip (recovered original; Drive backup lacks _2)
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Components:

```text
bdpprog 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs  5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin   bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel  1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Updater members:

```text
8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  UPDATE/MSB16-FW.BIN
2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  UPDATE/MSB16-FW.ID
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID
```

Main XOR-u64 `0xe933d723a7e10b7f`; MB XOR-u64 `0xfbe68d5997ae0de3`. All decoded versions remain `M16.R.0260`.

## M16.R.0260 physical acceptance evidence

Accepted physical sequence:

```text
Command>omni
Access right change successful!
Command>whoami
FRANK_OMNI
Command>omni
Access right change successful!
Command>whoami
boot
```

Physical conclusions:

```text
right5 -> right0 immediate OMNI elevation      PASS
whoami under right0 -> FRANK_OMNI              PASS
right0 -> right5 immediate OMNI downgrade      PASS
whoami after downgrade -> boot                 PASS
```

Post-login settling evidence:

```text
immediate first whoami on one session -> one-time Invalid command
second whoami before any omni          -> boot
omni as first command after reboot     -> success
wait >5 s after Command>, first whoami -> boot
```

Conclusion: short post-authentication settling/timing quirk; no ACL/OMNI patch required.

Primary record:

```text
docs/worklog/2026-09-14-m16r0260-physical-acceptance.md
```

## Corrective 0260 history

First 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
PHYSICAL FAIL / SUPERSEDED / DO NOT USE
```

Root cause was the still-stock early `_search_tbl()` ACL block while only the late path had been patched. Accepted corrected 0260 added the right0-universal exception to both paths. Reproducible scripts live in `patches/cli-omni/`.

Older superseded candidate:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
DO NOT USE
```

## Historical M16.R.0259 evidence

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

0259 established the accepted reset-proof foundation: root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival. Those properties are preserved by accepted 0260.

## Gate A evidence

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 0x04
AUDIO = 0x09
```

Gate A is CLOSED / PHYSICAL PASS.

## Gate B1 internal PARTY lifecycle evidence

Final accepted capture:

```text
saida(20260915-015218)
size    13047
MD5     d286e64d1e952ffa59e064b5fa328436
SHA256  4a2691f94f3c92229ff585a0f0f1f46b3424503818bd691b3dcd654f2ef4f2dd
```

Physical conclusions:

```text
party_set_sample_rate 1              PASS
party_listener_start                 PASS
native PARTY UI appears              PASS
FUNCTION_OF_SYSCON during PARTY      0x09 / AUDIO
party_stop                           PASS
native PARTY UI disappears           PASS
FUNCTION_OF_SYSCON after stop        0x09 / AUDIO
subsequent listener restart          PASS
PCM                                  NONE
```

Static lifecycle invariants + successful restart prove effective:

```text
IDLE -> LISTENER -> IDLE
```

Primary record:

```text
docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md
```

### B1 scope correction evidence

Later static reverse proved CLI `party_stop` ends in:

```text
a_amb_pause_app("playback")
```

without a `PSESONY` resume. Later physical behavior showed HOME blocked / `NOT.USE` until another normal AudioIn/playback path re-established ordinary ownership.

Conclusion:

```text
internal PARTY lifecycle PASS remains valid
CLI party_stop != product-level HOME teardown
```

Primary record:

```text
docs/worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md
```

## Native PARTY UI evidence

Physical B1 start displayed the Sony media-29 PARTY presentation before any PCM. Observed fields included:

```text
upper-left:  musical-note icon + PARTY Host
upper-right: musical-note icon + Main + S24.6Mbps
```

PARTY stop hid the presentation cleanly.

Classification:

```text
PB_MEDIA_AUDIO_PARTY=29 native UI     STATIC + PHYSICAL PASS
custom FrankenSony player UI          FALLBACK ONLY
```

## Gate B2-A evidence — target-only route closed

Physical command:

```text
func_switch 9
```

Result from TV:

```text
initial FUNCTION_OF_SYSCON  0x04
screen                      remained TV
final FUNCTION_OF_SYSCON    0x04
```

Conclusion:

```text
d_ifcon_set_target_function(9) alone != complete source transition
route CLOSED
```

## Gate B2-A evidence — SW20 route closed as source switch

CLI tree evidence from `saida(20260915-023433)` physically exposed:

```text
root -> psesony
func_switch(func):      function_switch [type]
func_sw20_input_switch: func_sw20_input_switch [InputFunction]
```

Latest accepted capture:

```text
saida(20260915-025056)
size    679
MD5     cc9ead8776d785dc3f9e4c6db100f895
SHA256  5ac7b079ec4da7e5eed8c2568891bae2008293819f7b1929c8f093393ba3913d
```

Physical result:

```text
func_sw20_input_switch 5         accepted
screen                           changed to AUDIO presentation
front-panel selected input       remained TV
FUNCTION_OF_SYSCON               remained 0x04 / TV
```

Conclusion:

```text
SW20 AudioIn/playback/UI path     PHYSICAL YES
SW20 real source switch           PHYSICAL NO / ROUTE CLOSED
```

The command also cleared the abnormal HOME/`NOT.USE` condition, supporting a playback/UI ownership resynchronization interpretation.

## Gate B2-B HOME evidence

Static native path:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

This is the accepted product teardown architecture. Physical validation remains pending.

## Gate B2 exact next evidence target

Reverse the normal FUNCTION transaction before another physical probe:

```text
FunctionCommand
 -> host processing
 -> command/status mapping
 -> playback/UI transition
 -> FunctionCommand reply
 -> effective FunctionStatus commit
 -> VFD update
 -> final UI synchronization
```

Relevant symbols and the exact continuation are indexed in:

```text
docs/FRANK_CONTINUITY_LOG.md
docs/CHAT_HANDOFF.md
```

A future B2-A PASS requires simultaneous agreement:

```text
screen/UI              AUDIO
front-panel/VFD        AUDIO
FUNCTION_OF_SYSCON     0x09
```

## Documentation evidence discipline

The permanent continuity history is part of gate completion from D-023 onward. Meaningful results must be promoted through the documented chain rather than left only in chat:

```text
worklog/evidence
 -> CANONICAL_STATE when truth changes
 -> FRANK_CONTINUITY_LOG
 -> DECISIONS when durable decision changes
 -> handoff when checkpoint changes
```

M16.R.0261 remains reserved for AirPlay integration after Gate B2/C.

## 2026-12-03 resume audit

[Documentary reconciliation and IFCON proof obligations](worklog/2026-12-03-resume-audit-ifcon.md). No fresh ELF or physical evidence; technical gate unchanged.

## 2026-12-03 B2-A stock reverse

[IFCON receive, XIF dispatch and separate playback/reply/status ledger](worklog/2026-12-03-gateB2-ifcon-xif-dispatch.md). Static stock ELF only; no new physical PASS. Client event 39 consumer is current dependency.

## Reversa Frank 09 raw evidence reconciliation

[Archive review and original capture verification](worklog/2026-12-03-reversa-frank-09-reconciliation.md), including stock callback-table anchors, exact source provenance and scope distinctions. No physical gate changes.

## 2026-12-03 — native client transition

[Native FunctionService and XMB transition](worklog/2026-12-03-gateB2-native-functionservice-state-machine.md): client consumer and state machine traced. Ordinary XMB application startup is the new host-origin candidate. The source transition controller produces a function-change message consumed by FunctionService; the player separately enters native playback. App descriptor, queue, ownership context, completion and rollback remain unproved. No new physical test, PCM or build. Accepted corrected 0260 identity comparison pending.

## 2026-12-03 — accepted firmware recovery

[Accepted 0260 binary recovery](worklog/2026-12-03-accepted-0260-binary-recovery.md): both original ZIPs supplied by operator. Suffix _2 is exact corrected physical PASS; unsuffixed is exact superseded physical FAIL. ZIP CRC, all accepted member hashes, inner 4.bin/rootfs/kernel/bdpprog verified locally. All four native X2 components used in prior reverse match accepted firmware byte-for-byte. Accepted and failed bdpprog differ in 12 actual bytes confined to documented 32-byte correction region; stock vs accepted differs in 151 bytes in 41 contiguous runs. No device actions.

## 2026-12-03 — accepted 0260 application transition queue

[Accepted 0260 application transition queue](worklog/2026-12-03-gateB2-accepted-0260-app-transition-queue.md): verified descriptor entry 14 = PseudoInputPlayer, selector 253, normal startup parameter construction, asynchronous queue/timer and permission path. ExecuteFunctionChangeRequest is invoked only on the startup branch with engage result zero, before application inactivation/initialization; completion is a separate application-state notification, not hardware acknowledgment. Remaining: supported origin/context for AirPlay, already-active app branch, exact failure/rollback and hardware completion. No physical test or PCM.

## 2026-12-03 — active input-player discriminator

[Active input-player discriminator](worklog/2026-12-03-gateB2-active-player-discriminator.md): accepted 0260 static analysis confirms that generic application startup is not a universal input switch. Same current/target app can bypass inactivation and forced exit; initialized/active states bypass fresh GUI initialization, and active state bypasses activation. FunctionService has a distinct already-active input-player branch with status request and playback input change, plus HOME/failure handling. PseudoInputPlayer requests termination on startup playback failure. Application completion alone is not hardware/source completion. Host origin, safe event-loop integration and full rollback/physical confirmation remain open. Zero PCM; no new physical test.

## 2026-12-03 — retrospective audit hold

[Retrospective audit — first evidence-backed report](worklog/2026-12-03-retrospective-baseline-and-post-0260-audit.md): engineering AUDIT HOLD remains active at pre-audit 099f25e63230266be91c89046a733cf64bb3037e. Recovered exact archived Sony 0257; compared complete decoded partition payloads and rootfs content/metadata with exact accepted 0260. Only documented kernel/rootfs changes found; 151 executable byte differences all within documented footprints. Four X2 modules and 28 selected native function bodies unchanged. Historical physical acceptance retained within scope, not general stability certification. 0260 audit ACL matrix is a model self-check, not independent execution of both machine-code paths. 0258/0259 package bytes and exhaustive raw historical/tool review still pending; no new device actions or gate promotion.

## 2026-12-03 — correctness audit (hold remains)

[Correctness audit: OMNI and AirPlay signal integrity](worklog/2026-12-03-audit-omni-and-airplay-signal-integrity.md): AUDIT HOLD continues. Independent bounded offline interpretation of actual decisions in stock, failed and accepted executable (384 cases) confirms corrected 0260 preserves each native filter's non-OMNI behavior; historical claim of identical matrices was wrong. Exact archived TEST5 package recovered and verified; its session-control success is historical, not proof of PCM continuity/quality. Original config permitted interruption and disabled statistics; stdout has no delay/flush/stop feedback. No old feeder or config is production-approved. Native PARTY candidate corroborated in exact accepted components; signal integrity, native processing and timing still unproved. No firmware/runtime modifications or device actions.

## 2026-12-03 — sequential correctness review (AUDIT HOLD)

[Sequential correctness review: Gate A and B1](worklog/2026-12-03-audit-gateA-B1-completion-evidence.md): audit hold remains. Gate A native registry semantics revalidated on accepted ELF plus original operator evidence. Getter fallback can return success with cached value; not an independent physical confirmation. B1 observed start/UI removal/restart and stable registered source retained; CLI handlers discard lower results, duplicate initialization returns zero, and uninit can set logical IDLE before lower completion. Thus previous claim that restart alone proves successful full internal cleanup is too strong. No new failure observed on device, no firmware defect asserted. Native HOME path reconfirmed as request path, not completion barrier. Carry explicit lower-layer completion/resource-release validation into B2-B/C prerequisites; no repeat of old CLI tests.

## 2026-12-03 — B2 transition correctness audit (hold remains)

[B2 correctness audit](worklog/2026-12-03-audit-B2-transition-completion.md): accepted 0260 code and original three B2 captures rechecked. Prior rejection of target-only and playback-only routes upheld. Native status update precedes input-switch result, and its return is not tested by the active-player branch; lower status wrapper does not propagate hardware result. Native playback refresh does check several negative lower-layer returns, so do not generalize that all Sony results are ignored. Engagement/activation and timeout are application control evidence, not physical source acknowledgement. HOME failure request is not rollback or lower-resource release. Preserve existing B2 physical criteria and B1 cleanup qualification. Audit hold remains; next audit dependency is the already documented PCM format/timing/processing chain, independent of new B2 engineering.

## 2026-12-03 — upstream and volume audit (hold remains)

[Shairport release and volume policy review](worklog/2026-12-03-audit-shairport-563-and-master-volume.md): operator reaffirmed Sony master volume and native controls. Upstream latest stable as of Dec 3 is 5.6.3 (Nov 10); evaluate as separate candidate, not automatic promotion from historical 5.5.1. Official release notes and tagged source reviewed; Classic DACP volume commands, timing and telemetry improvements relevant, FFmpeg decoder/dependency change needs target qualification; stdout still lacks native completion/timing/volume callbacks. No builds/device changes, AUDIT HOLD remains.

## 2026-12-03 — approved upgrade direction and qualification (hold remains)

[5.6.3 migration qualification](worklog/2026-12-03-audit-shairport-563-migration-qualification.md): operator approved upgrade direction; 5.6.3 preferred target, not yet validated or installed. Exact upstream commit 7ce90d89529dd760488f20592a7cbff626672f6c, 429 commits ahead of TEST5 upstream. All three old patch preimages occur once in tagged code (mDNS file moved); necessity and behavioral validity not established. FFmpeg default and deprecated decoder/discovery components require separate compatibility/security qualification. Host-only deterministic ALAC round trip passed 264600 stereo frames byte-for-byte; not a Shairport or ARM target test. No product build or device change; engineering AUDIT HOLD stays active.

## 2026-12-03 — native PCM contract audit (hold remains)

[Native PCM buffer-contract audit](worklog/2026-12-03-audit-party-pcm-buffer-contract.md): accepted executable, liblp, driver and X2 hashes reverified. Four-byte frames and native sample-rate mapping corroborated. AudioIn driver allocates 131072-byte ring but fullness query uses distinct 15872-byte prospective-occupancy threshold; native write branch can discard older buffered data on overflow while reporting success, unlike alternative reject branch. Consumer reservation, release and DSP output timing are separate; byte counter advances when data is offered, not at acoustic output. Native first-output branch also unmutes routes, so preserve and test master mute semantics. No endianness, exact acoustic delay or downstream DSP equivalence claimed. Review existing native processing and master-volume evidence next. Engineering AUDIT HOLD remains; no build, runtime or physical action.

## 2026-12-03 — native processing and master-volume audit (hold remains)

[Native SOUND EFFECT and master-volume correctness review](worklog/2026-12-03-audit-native-sound-effect-master-volume.md): exact accepted bdpprog, liblp and driver rehashed; common AudioIn dispatch and model-conditional native audio policy reconfirmed. Four DSP effect query functions have additional configuration/stream gates, so common ingress is not universal effect activation proof. Native PARTY volume/mute requests, IFCON event registration and cached readback confirmed; increasing volume can request unmute, and receipt flag is not value-correlated acknowledgement. Shairport 5.6.3 actual player requires backend volume-range parameters for hardware-only attenuation; volume callback alone is insufficient, ignore-volume is not safe native mapping, non-mute volume update calls unmute. Keep D-026, no gain implementation selected, no physical acceptance promoted. Audit hold remains. Next audit review: remaining ownership/session/standby and outstanding provenance/qualification ledger; no engineering resume.

## 2026-12-03 — session and standby audit (hold remains)

[Session ownership and native standby audit](worklog/2026-12-03-audit-session-ownership-native-standby.md): pinned Shairport 5.6.3 RECORD signals activity before player creation/PCM; prepare return not checked at caller, stop/flush and RTSP teardown are distinct, active state has grace and is not a Sony ownership token. Classic interruption policy also depends on effective launch options; historical TEST5 allowed interruption. Sony stock PARTY listener sends conditional native active/idle notifications and playing-music flag before lower start/after stop paths; failure and completion are not guaranteed by those requests. Preserve D-016/020/025/026, require readiness, current-session ownership and native cleanup/standby validation, no synthetic keepalive. No new implementation or physical authorization. Sequential topical audit has now reviewed B2, PCM, processing, volume and sessions; remaining provenance/qualification and final acceptance-debt consolidation are open; audit HOLD remains.

## 2026-12-03 — consolidated audit disposition (hold remains)

[Consolidated retrospective disposition and session defaults](worklog/2026-12-03-audit-consolidated-disposition-and-session-defaults.md): operator delegated coherent concurrency/default selection and reaffirmed native Sony standby. Initial 5.6.3 target configuration: allow_session_interruption=no, session_timeout=60, active_state_timeout=10.0; statistics=yes during qualification. These are upstream defaults except diagnostic statistics; no runtime file changed. Clean end is not a 60-second wait; active grace is not HOME authorization; optional bounded handover grace requires measured need, not a standby timer. Corrected live ZIP filename to exact recovered _2 (hash authoritative), scoped B1 claims, target-version and hold navigation. Main tree before this commit differs from frozen cursor in 19 Markdown paths, zero non-Markdown paths. Topical retrospective review complete within reviewed scope, exhaustive provenance/target/physical evidence still open. No demonstrated reason to replace accepted 0260. AUDIT HOLD persists until explicit operator release.

## 2026-12-03 — remaining provenance and package verification (hold remains)

[Remaining provenance and envelope verification](worklog/2026-12-03-audit-remaining-provenance-and-envelope-verification.md): locally rehashed five available ZIPs, CRC all members PASS; accepted 0260 four member identities verified, six Sony BIN/ID pairs across stock/failed/accepted passed version/size/raw XOR. Archive 09 all 37 manifest entries verified. Drive transfer records are rejected 0258 r2, not accepted r3. Legacy Drive 0259/0260 names explicitly ruled out by different sizes and provider checksums. GitHub Actions artifacts API total 0 and releases empty; title searches did not recover accepted intermediate packages or TEST6.1/raw audio captures. Permanent Drive backup of exact accepted ZIP still not confirmed; available connector upload requires a connector file reference, not local attachment path. Missing evidence remains explicitly open, no manufactured replacement. Main engineering chain review retained, no reason to reflash; no device action. AUDIT HOLD continues pending operator release.

## 2026-12-03 — retrospective audit closed by operator (D-028)

Operator explicitly closed retrospective audit on 2026-12-03, accepted missing historical packages as non-blocking and released offline engineering for due corrections followed by continuation. Preserve corrected 0260; no reflash. Earlier audit records are historical, not active holds. Remaining acceptance obligations are prospective gates, not a reopened retrospective audit. See [closure and corrective acceptance ledger](worklog/2026-12-03-audit-closure-and-corrective-acceptance.md).

## 2026-12-03 — B2 offline engineering resumed

[Resumed B2 offline: observation contract](worklog/2026-12-03-b2-resume-observation-contract.md): rehashed exact corrected ZIP and four previously verified X2 modules. FunctionService distinguishes XMB focus requests from actual function-command state-machine admission; inspected status-change callback logs only, host function-change message does not alone drive playback, and Update has an enable gate. No universal host-origin switch yet established. Added host-only acceptance oracle tests (256 observation combinations, 64 HOME combinations, explicit historical negative fixtures, B2-closed guard). Four tests passed; this is policy specification, not execution of native or future backend. Shairport 5.6.3 local build blocked by missing FFmpeg/Avahi development pkg-config entries and Zig; separate build environment qualification required. No physical action, no PCM, no firmware change. Next: resolve legitimate native request origin and completion; retain audit-corrected criteria.

## 2026-12-03 — B2 readiness and receiver qualification preparation

[B2 readiness and host qualification](worklog/2026-12-03-b2-readiness-and-563-host-qualification.md): local hashes of four native X2 modules match accepted extraction. Main-app-ready initializes function service before enabling update; native standby flag is separate and checked in main state idle path. No new source origin or physical discriminant. Persisted tested deterministic ALAC reference script; local host FFmpeg roundtrip 264600 frames/1058400 bytes identical, five deliberate corruption/length/channel/order mutations rejected. Added manual-only isolated 5.6.3 host qualification workflow, pinned upstream; not executed, no target build. Local development libraries missing and GitHub DNS fails. Do not promote host reference to Shairport PCM/ARM validation. No firmware/device action. Next B2 native-origin dependency unchanged; receiver host build separately pending.

## 2026-12-03 — Shairport host qualification execution receipt

Receiver qualification run 47178488645, job 144510845839, triggered by scoped push commit 6a6635d938e1212c50ac3f880a0cef99652f02ee. GitHub reports in_progress; setup and checkout passed, dependency installation running, tests/compile pending at readback. Local exact recorded Python scripts rerun: four source-policy tests PASS; FFmpeg 7.1.5 ALAC reference PASS 264600 frames / 1058400 bytes, SHA256 ce0aef2b91ad8d5dd97daeeef5ec30f71903213cf1ad38bdc2ddde2eab911afc. Local dev pkg-config dependencies unavailable; no local Shairport build. Workflow adds path-scoped push trigger, explicit bash pipefail and 5.6.3 version check. Review run/job logs and artifacts before changing qualification status; no target build, device action or firmware change. B2 remains open. [Run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47178488645).

## 2026-12-03 — host CI timeout correction

Host qualification run 47178488645/job 144510845839 CANCELLED in dependency installation; setup/checkout PASS; PCM tests and compile skipped. APT planned 110 MB, 113 new packages and 3 upgrades; downloads from azure.archive.ubuntu.com began at 18:51:34 UTC and cancellation at 19:11:38 UTC, consistent with configured 20-minute job limit, not a confirmed compiler or dependency resolution error. No artifacts because out was created after APT. Corrective workflow: 60-minute job ceiling, --no-install-recommends (same explicit dependency list), Acquire::Retries=3, create out before APT and tee logs with pipefail. Scoped push triggers new host-only run. No device or firmware changes; qualification remains pending until actual build evidence. [Cancelled run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47178488645).

## 2026-12-03 — host compile succeeded; release identity check corrected

Run 47182609919/job 144525734066: dependency installation and host-only reference tests PASS; configure, make -j2, link, CONFIG_FFMPEG/AVAHI/OPENSSL and absence of AIRPLAY_2 checks PASS. Binary --version executed successfully and emitted 7ce90d8-FFmpeg-OpenSSL-Avahi-stdout-metadata-sysconfdir:/usr/local/etc. CI failure was the subsequent grep for literal 5.6.3, because previous shallow fetch used commit without tag; upstream verify-gitversion uses git describe --tags --dirty --broken --always. Upstream tag API confirms lightweight 5.6.3 points to exact pinned 7ce90d89529dd760488f20592a7cbff626672f6c; configure.ac declares 5.6.3. Corrected fetch to explicit tag, retained independent exact SHA check, added exact tag assertion and anchored version prefix. No upstream source patch. Prior run is host compile/link PASS but full CI failure; final evidence checks not completed. Artifact 15765220873 uploaded. New scoped push runs qualification again; no target build, hardware/firmware change, or Gate B2 promotion.

## 2026-12-03 — Shairport host qualification PASS; ARMv6 dependency qualification

[Shairport host PASS and ARMv6 decoder qualification](worklog/2026-12-03-shairport-host-pass-armv6-decoder-qualification.md): run 47183202919/job 144527852341 SUCCESS, exact 5.6.3 tag/SHA, unmodified Classic with FFmpeg/OpenSSL/Avahi, version-only execution, four reference-policy tests and FFmpeg reference equality PASS. Artifact 15765364931 size 25426, provider digest 279b9fee5ffbd6406bccca317ed0a7986278b7153703f44f0763e4bf4535c017, expires Dec 17; logs reviewed, ZIP not downloaded. Added isolated ARMv6 soft-float FFmpeg 7.1.5 dependency qualification CI and file-only diagnostic; source tag pinned, emulated reference decode planned. New workflow not yet qualified, no complete Shairport ARM build or old-kernel/device proof. B2 native source-origin/completion remains open, Gate C blocked. No device action.

## 2026-12-03 — ARMv6 CI QEMU help correction

ARMv6 qualification run 47186866425/job 144541141060 FAILURE: APT installed host dependencies including qemu-user 8.2.2 and ffmpeg; ffmpeg -version succeeded. The next informational command qemu-arm -cpu help exited 1, aborting Host tools under set -e. Zig, FFmpeg build, ELF checks and actual ARM decode were skipped. Corrected only informational query: collect stdout/stderr, accept status 0 or 1, independently require exact arm1136 CPU line, record qemu version. Real build, emulation and PCM comparison remain strict. Artifact 15764439413 retained by CI. New path-scoped push triggers retry; no firmware or device changes; host Shairport PASS unchanged. [Failed run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47186866425).

## 2026-12-03 — ARMv6 workflow syntax restoration

Run 47188017545 FAILURE before job creation (jobs empty). Readback of d96824fe8207c70486d3e2057654d334e31c94c0 revealed malformed workflow: a duplicated trailing section and truncated grep line caused by JavaScript replacement string dollar-apostrophe expansion. Restored exact previously runnable workflow from 455c4ee657fea3e6a00073c6eb141674ff6db499 and applied only QEMU help correction using callback replacement; verified inverse replacement recovers base byte-for-byte, one Zig step and one evidence upload step. No compiler/emulation result in this failed run. No firmware changes. New path-scoped push retries CI; verify actual results.

## 2026-12-03 — isolate cross-compiler sanity failure

ARMv6 run 47188271312/job 144546273217: host tools, QEMU arm1136 check, Zig 0.16.0 and exact FFmpeg tag/SHA checkout PASS. FFmpeg configure initial executable compiler test FAIL; make, diagnostic link and decoding skipped. Internal ffbuild/config.log was not archived, so exact compiler/linker cause not established. Reviewed pinned configure: non-generic ARM cpu injects -mcpu into compile/assembler/link flags; generic probes architecture from compiler macros. Wrapper already fixes ARM1136 softfloat. Use --cpu=generic to remove conflicting extra spelling, retain wrapper flags; add macro checks, static trivial executable link with verbose output and ARM1136 QEMU execution before configure. Set absolute configure logfile in artifact directory and print tail on failure. No change to FFmpeg source, no reduced acceptance criteria, no device action. Hypothesis not confirmed; new CI required. [Failed run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47188271312).

## 2026-12-03 — ARMv6 decoder qualification PASS, old-kernel dependency

[ARMv6 FFmpeg emulated decode PASS](worklog/2026-12-03-ffmpeg-armv6-emulated-decode-pass.md): exact run 47188815594/job 144548237893 SUCCESS at d65cd856881d8133d63b3f921a7bc299c7212683; Zig 0.16.0, FFmpeg 7.1.5 static diagnostic ELF32 ARMv6 little endian soft-float, QEMU arm1136 decode 264600 frames / 1058400 bytes, cmp and SHA256 equality PASS. Diagnostic SHA256 ca5678b85b00b3d8b2486356e27cba660ce2cc452ffa50d04c5c177a76bca944. Artifact 15766124753, 137700 bytes, provider digest f2be820fa93fa531392ab5b7fb88f87f4b0caa512ad4f06fbb55672c7e38f6c1, expiry Dec 17. Logs and metadata checked; ZIP not downloaded. Important independent blocker: compiler verbose triple armv6-unknown-linux5.10.0-musleabi; QEMU user mode does not establish Linux 2.6.35 compatibility. Next receiver qualification dependency is old-kernel ABI/toolchain feasibility and complete Shairport dependencies, not redoing passed decoder test. B2-A source-origin and completion still open; Gate C blocked. No product runtime, firmware or device change.

## 2026-12-03 — legacy kernel ABI inventory

[Legacy kernel ABI inventory prepared](worklog/2026-12-03-legacy-kernel-abi-inventory-prepared.md): official Zig 0.16 release docs, musl supported-platform docs and QEMU user-mode docs establish distinction between CPU and kernel compatibility. Upstream Linux v2.6.35 tag resolves to 9fe6206f400646a2322096b56c59891d530e8d51; ARM header/table reviewed. Added separate scoped CI for representative libc thread/timed wait, clocks, local socketpair/poll and urandom file operations; collects QEMU syscall traces with normal and reported old uname, compares names to pinned ARM EABI header. No simulated ENOSYS, no actual old kernel, no product runtime or deployment. CI success means inventory collected, not legacy kernel PASS. Review unknown/absent names and fallbacks; actual old-kernel execution or supported alternative toolchain remains required. B2-A native origin/completion still open.

## 2026-12-03 — legacy ABI inventory PASS and real guest test preparation

[ABI inventory PASS and isolated legacy guest probe](worklog/2026-12-03-legacy-abi-inventory-pass-and-guest-probe.md): run 47196144928/job 144574681718 SUCCESS, both user-mode runs completed. Both inventories recognize 19 distinct ordinary syscall names, 18 header-listed and clock_gettime64 absent from upstream 2.6.35, six observed per run. Musl v1.2.5 upstream mirror source clock_gettime.c confirms ENOSYS time32 fallback, __timedwait.c relative timeout handling; exact Zig bundled backports not yet inspected. Artifact 15768244272, 11204 bytes, provider SHA256 548a3c6f1ddd2be40a688c82a5cb4a4c7c6c694e1e2e2ea9626ab229351ac4d2, expiry Dec17, logs/metadata reviewed, ZIP not retrieved. Prepared separate full-system QEMU ARM1136 Versatile guest using archived Debian 2.6.32 kernel and custom diagnostic-only initramfs, no network, no Sony files. Test raw clock64 ENOSYS and existing libc probe result under real old guest kernel. Guest kernel archive URL verified, digest recorded at fetch (not independently pinned); 2.6.32 generic guest does not certify Sony 2.6.35. No local execution or device action; B2 and Gate C unchanged.

## 2026-12-03 — correct legacy guest CPU mismatch

Guest run 47197340746/job 144579012740 FAILED before userspace: kernel decompresses, then "unrecognized/unsupported processor variant (0x4117b363)" under ARM1136; QEMU timeout 124. Host tools, archived kernel download and initramfs compile succeeded. Kernel SHA256 73165e27d6f80536b0a803bd3e7c5735860df8c9056316be95c32ace4ebdaba9, artifact 15771720990. Debian's documented Squeeze versatile kernel boot uses VersatilePB default ARM926EJ-S (https://wiki.debian.org/ArmEabiHowto; https://www.qemu.org/docs/master/system/arm/versatile.html). Corrected exploratory guest to ARM926 with separately compiled ARMv5TE soft-float diagnostic binaries; require ELF evidence and pin observed kernel digest for repeatability (not independent signature verification). This is deliberately a generic old-kernel ARM EABI fallback test, not ARM1136/ARMv6 target certification; earlier ARMv6 QEMU-user decoder PASS remains independent. No relaxation of raw ENOSYS, child operation or guest PASS markers. Actual Sony 2.6.35 and ARMv6 old-kernel proof remain pending. No device action. [Run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47197340746).

## 2026-12-03 — isolated legacy kernel fallback PASS

[Legacy guest fallback PASS](worklog/2026-12-03-legacy-guest-fallback-pass.md): run 47201378438/job 144593653933 SUCCESS, exact main 347d539bc18ada07089856760197b74e3d3a3c8a. Real Debian Linux 2.6.32-5-versatile (2.6.32-48), ARM926EJ-S/ARMv5TEJ QEMU system, Zig 0.16.0 static ARMv5TE soft-float diagnostics. Raw clock_gettime64 returns -1 errno38 ENOSYS, child representative libc probe PASS, wait status 0, explicit guest PASS marker, normal emulator exit on guest restart. Clocks, pthread synchronization/timed wait, local socketpair/poll, urandom read passed. Kernel pinned SHA256 73165e27d6f80536b0a803bd3e7c5735860df8c9056316be95c32ace4ebdaba9. Artifact 15772113874 7402 bytes provider digest 379d44c1d15ddaa9a1c4bee573df7c2a99fb3f6a82ddd1f1e84bdc15141d99d4 expiry Dec17. Logs/metadata reviewed, ZIP not independently retrieved. Old kernel fallback works for this probe, not full ARMv6 receiver or Sony certification. Next qualify actual ARMv6 receiver dependencies and complete receiver with real old-kernel tests where feasible; B2-A native source origin/completion remains open; Gate C blocked. No device action.

## 2026-12-03 — receiver ARMv6 core dependencies prepared

[Receiver ARMv6 core dependencies prepared](worklog/2026-12-03-shairport-armv6-core-dependencies-prepared.md): exact historical TEST5 dependency sources popt 1.19, libconfig 1.7.3 and Mbed TLS 3.6.6 pinned to verified commits; retain only explicit previously justified Mbed TLS urandom config in diagnostic build, not legacy Shairport patches. New separate CI compiles static core libs and ARM1136 file/network-free probe for option/config parsing, SHA256 known-answer and entropy API success. No receiver binary or firmware upload. Avahi/D-Bus are distinct unresolved build and service dependencies; Avahi 0.9-rc5 evaluated as laboratory candidate (not production decision), D-Bus 1.16.2 tarball SHA verified against Buildroot listing; no discovery build in this checkpoint. Complete Shairport ARMv6 build remains pending. Prior ARM and legacy guest passes unchanged, no physical action.

## 2026-12-03 — Core dependency PASS and D-029

[Core dependency PASS and D-029 current-version policy](worklog/2026-12-03-receiver-core-pass-and-current-version-policy.md): run 47202826485/job 144598840935 SUCCESS, static ARMv6 popt 1.19, libconfig 1.7.3, Mbed TLS 3.6.6 probe passed parse, SHA256 known-answer and entropy API; artifact 15773612815 95794 bytes SHA256 60411e9f123d523496171fb6a089056391cb3dd191707524d4968525da591bdb expires Dec17; logs/metadata reviewed, ZIP not independently retrieved. Operator directs newest released versions first, downgrade only documented incompatibility or physical impossibility. Updated candidate inventory: FFmpeg 9.1, libconfig 1.8.3, Mbed TLS 4.3.0, D-Bus 1.16.4 (release evidence, source pin pending), Avahi 0.9-rc5 candidate, popt 1.19 latest confirmed. Preserve previous passes, not production approval. New independent FFmpeg 9.1 ARMv6 workflow repeats exact PCM test; old workflow untouched. Mbed TLS 4.x API/build and libconfig update require separate tests; Avahi/D-Bus build remains pending. No device action; B2/C unchanged.

## 2026-12-03 — FFmpeg 9.1 PASS; modern core prepared

[FFmpeg 9.1 ARMv6 PASS and modern core prepared](worklog/2026-12-03-ffmpeg-91-pass-modern-core-prepared.md): run 47204645507/job 144605346782 SUCCESS, pinned n9.1 commit 74e4393595cf2b5857f0da925c4e0dd74ea306e5, 264600 stereo frames at 44100Hz/1058400 bytes identical to reference SHA256 ce0aef2b91ad8d5dd97daeeef5ec30f71903213cf1ad38bdc2ddde2eab911afc. Probe SHA256 a9e975bae0d712c9c442290ad09646fe57b7bcaf7fc87e596166bb79586f5067, artifact 15772594830 138043 bytes provider digest 89c33f120e37b32dde1b0d9bc255bd2aaaea4bd6f2673688f5a643664c3f7848 expires Dec17. Logs/metadata verified, ZIP not retrieved. D-029: 9.1 preferred integration candidate, 7.1.5 regression only. New independent modern core workflow with libconfig 1.8.3, Mbed TLS 4.3.0 and pinned TF-PSA-Crypto, popt 1.19 unchanged. PSA SHA256/random and SSL context smoke tests under ARM1136, retained explicit entropy device config for laboratory; no receiver runtime or entropy quality proof. CI pending. Discovery stack pending. No B2/C promotion or device action.

## 2026-12-03 — Modern core CMake archive tool correction

Modern core run 47206937098/job 144613587490 FAILURE: host tools and Zig passed; popt 1.19 and libconfig 1.8.3 compiled and installed. Mbed TLS 4.3.0 generated files and TF-PSA-Crypto objects compiled through 69%; static archive creation failed with "Error running link command: no such file or directory". No final probe or runtime test. Original CMake invocation passed bare llvm-ar/llvm-ranlib as cache paths, unlike successful Autotools invocations; probable path resolution issue, exact missing executable not established because original generated link.txt/cache not retained. Resolve absolute executable paths, test target object archive creation/indexing before CMake, set explicit FILEPATH entries, print cache and enable verbose build. Preserve CMake generated link commands/cache/config log even on failure. Artifact 15774891506 (34473 bytes, provider SHA256 d355b814e467c3fef19b1a68a98a076e49d200692c882f9deb3a9eafaa6fa085) uploaded, logs checked, ZIP not downloaded. No version/source/entropy policy changes, no downgrade, no device action. Retry pending. [Run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47206937098).

## 2026-12-03 — Modern core PASS; D-Bus qualification prepared

[Modern core PASS; D-Bus qualification prepared](worklog/2026-12-03-modern-core-pass-dbus-qualification-prepared.md): run 47209223258/job 144621796476 SUCCESS at b5d785d0f34db4629cf82bf9bda5da16aa95390d. Absolute LLVM archive paths and archive smoke passed; installed static popt 1.19, libconfig 1.8.3, Mbed TLS 4.3.0/TF-PSA-Crypto; ARM1136 probe passed parsing, PSA initialization/SHA256/random API and SSL context. Artifact 15776923120 107931 bytes provider SHA256 ad6dac1227f76310c1c519a316d55c4d275a781dddf3d3a3bb3e7aa8755dfc2f expires Dec17; logs and metadata reviewed, ZIP not independently retrieved. D-029 retained. Next new isolated D-Bus 1.16.4 / Expat 2.11.0 CI, static ARMv6 libraries and daemon/client, private same-user Unix socket method roundtrip, no host system bus or Sony network. Source pins recorded; no old-kernel or discovery service acceptance. Avahi integration pending. No device action; B2/C unchanged.

## 2026-12-03 — D-Bus Meson option correction

D-Bus qualification run 47233374450/job 144705980867 FAILURE (Dec3 local/Dec4 UTC). Expat 2.11.0 exact source compiled to static archive, installed and pkg-config version check PASS; no runtime XML proof yet. D-Bus 1.16.4 archive SHA256 matched pinned digest. Meson 1.3.2 rejected unknown embedded_tests option before compilation. Upstream NEWS explicitly documents rename to intrusive_tests since 1.15.92 and false for normal builds: https://sources.debian.org/src/dbus/1.16.4-1/NEWS. Reviewed 1.16.2 meson_options.txt for other passed options; exact 1.16.4 options page inaccessible, CI already archives exact file, now also prints it. Replaced only obsolete -Dembedded_tests=false with -Dintrusive_tests=false, preserving same disabled instrumentation policy and all runtime tests. Artifact 15786344852, 20802 bytes, provider SHA256 7f7d1512df7c8208461e21cf6a77e495f25e640459c0a6a5107c239c09426e6c; log checked, ZIP not retrieved. No source/version downgrade or device action. Retry pending. [Run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47233374450).

## 2026-12-03 — D-Bus Meson compiler stdin probe correction

Second D-Bus run 47234103193/job 144708533828 FAILURE: Expat static build and version check, D-Bus tarball hash, corrected Meson option parsing succeeded. Meson 1.3.2 Clang detection failed before D-Bus compile: zig error unsupported argument arm1136jf_s to -mcpu=. Read exact Meson 1.3.2 mesonbuild/compilers/detect.py, _get_clang_compiler_defines invokes compiler + ['-E','-dM','-'] via stdin (https://github.com/mesonbuild/meson/blob/1.3.2/mesonbuild/compilers/detect.py). Existing wrapper works on named files, including prior FFmpeg macro check; hypothesis Zig stdin preprocessing uses different argument handling, not proven yet. New wrapper materializes actual stdin for -E with '-' to temporary .c/.cc, preserves other args and fixed CPU/ABI, ordinary compile path unchanged. Strict preflight for both C/C++ exact Meson-style invocation with sentinel and ARM_ARCH=6/no VFP PCS, plus static smoke under QEMU; no fake macros, no CPU/ABI downgrade. Failure before build will preserve stderr and available evidence. Artifact 15788795230 21151 bytes provider SHA256 ab4166be8827f129bdc4ac303a806cf260b2a7a5f9607b09bf12d4d0e6c1129b expires Dec18 UTC; logs/metadata checked, ZIP not downloaded. No versions changed or runtime criteria relaxed; no device action. Retry pending.

## 2026-12-03 — D-Bus Meson linker support upgrade

Third D-Bus run 47234610223/job 144710283238 FAILURE. C/C++ stdin macro preflight and ARM static smoke passed, Expat compiled/installed, pinned D-Bus archive hash matched. Meson 1.3.2 advanced past compiler detection but rejected linker version stdout "zig ld 0.16.0". Official Meson 1.6.0 release notes explicitly introduce zig ld support (https://mesonbuild.com/Release-notes-for-1-6-0.html); verified latest GitHub release 1.12.1 dated 2026-09-22 and exact tag mesonbuild/linkers/detect.py branch for zig ld. Upgrade host Meson in isolated venv to pinned package version 1.12.1 (package digest not independently pinned); no fake version output. Add actual static-library/executable Meson smoke with ARMv6 ELF/static/QEMU checks and preserve log. Exact 1.12.1 ArLinker and Ninja backend still request thin archives for internal uninstalled libraries; scoped real LLVM archiver wrapper maps only csrDT/csrT to regular csrD/csr, preserves other arguments, proactively avoids potential thin archive incompatibility, smoke tests the result. D-Bus and Expat version and runtime criteria unchanged. Artifact 15786629757, 27782 bytes, provider SHA256 8db354d9c09321bf55b38a5c5a8b0adb502af1614a70f167dc3ddb7d4501d766, logs checked, ZIP not retrieved. No device action. Retry pending. [Run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47234610223).


## 2026-12-03 — D-Bus PASS; Avahi qualification prepared

[Detailed evidence](worklog/2026-12-03-dbus-pass-avahi-qualification-prepared.md): D-Bus run 47235166958/job 144712235889 SUCCESS at 36f97b297e2303024c3d22d5a03a49781870a98f. Meson 1.12.1 static archive/executable smoke and C/C++ stdin macros passed; Expat 2.11.0, D-Bus 1.16.4 static ARMv6 ELF32 daemon/client, private same-user Unix socket ListNames roundtrip passed under QEMU ARM1136. Artifact 15788082272, 64561 bytes, provider SHA256 b5c97f980d118a5cde12fcc1d4449fbae882808cf8c1327160faa2b4718f92d6, expires Dec18 UTC; log and metadata reviewed, ZIP not retrieved. New Avahi v0.9-rc5 pinned commit 71b640e686964efb27cb708f4457ffaed183c319 and libdaemon 0.14 pinned tarball SHA256 fd23eb5f6f986dcc7e708307355ba3289abe03cc381fc47a80bca4a50aa6b834. New separate CI at ee56164a80407ac311b02fe0c77a6b84a6ed1059 reuses unchanged D-Bus/Expat script and tests static daemon version and client/common poll/TXT pair, not live mDNS. CI pending; no Sony old-kernel, service or receiver acceptance; no physical action, B2-A open, C blocked.


## 2026-12-03 — Avahi PASS; integrated receiver prepared

[Detailed evidence](worklog/2026-12-03-avahi-pass-integrated-shairport-prepared.md): Avahi run 47237112362/job 144718922129 SUCCESS at c994451d0210a7ca694a2fc9487cda8cf9bff1e1. Full libdaemon 0.14 build/install after example-only POSIX header correction, static Avahi 0.9-rc5 ARMv6 daemon --version, static client/common link and poll/TXT pair probe passed; D-Bus private ListNames requalification passed. Artifact 15789676709, 129779 bytes, provider SHA256 a93c74e587a7d5cdc1eadb2e1b3d9d4e9a518a1267bde7b3b841e7c04485e6b8 expires Dec18 UTC; log and metadata reviewed, ZIP not retrieved. Integrated Shairport 5.6.3 Classic workflow reuses discovery and modern core scripts, exact FFmpeg 9.1 compile and byte-equality probe steps with separate target prefixes. Pinned Shairport configure.ac explicitly supports Mbed TLS 4 TF-PSA-Crypto; static transitive dependencies supplied as real linker flags, no fake configure answers, no old receiver patches. Version-only QEMU and static ARMv6 ELF checks required. Initial integrated workflow 2f2bf13dff3207441d7942e519c4f0198fafeea0 malformed by JavaScript dollar-apostrophe substitution; corrected immediately with callback replacement at 3369aa6963d9fabb664080f5fb306cb81255ff60, exact FFmpeg section and single upload step verified by readback. CI pending; no local build, actual receiver session, mDNS operational, legacy Sony kernel or physical acceptance. B2-A open, Gate C blocked; no device action.


## 2026-12-03 — Integrated Shairport PASS; isolated startup prepared

[Detailed evidence](worklog/2026-12-03-integrated-shairport-pass-isolated-startup-prepared.md): Integrated run 47238240957 SUCCESS at 3369aa6963d9fabb664080f5fb306cb81255ff60. Jobs API timed out; downloaded artifact 15790316995 (365506 bytes), locally computed SHA256 77a21508e23cd6ba8d765b8f818b438614d71e15e526611638d99792d654d123 equals provider, every ZIP member CRC passes. Evidence records pinned Shairport 5.6.3 commit 7ce90d89529dd760488f20592a7cbff626672f6c, ELF32 ARMv6 little-endian static soft-float flags 0x5000200, 8370656 bytes, CI-reported binary SHA256 c8dfe48f7511132d339f264353af6e71cc868e2046970a8f2603e10aa155da6a, version 5.6.3-FFmpeg-libdaemon-mbedTLS-Avahi-stdout-metadata-sysconfdir:/usr/local/etc. Binary not in ZIP; binary hash not independently recomputed. FFmpeg probe 264600 stereo frames and identical reference/decoded SHA256 ce0aef2b91ad8d5dd97daeeef5ec30f71903213cf1ad38bdc2ddde2eab911afc; core PSA and Avahi poll/TXT and private D-Bus evidence confirmed. No real session or old-kernel proof. Prepared isolated startup extension ba39bf3c9a201e9f32d145132fc4377b68c6cfbf to existing integrated workflow: fail closed unless private network and mount namespaces, veth ends local, no default route, private D-Bus root policy, Avahi IPv4 only with lab-only no-drop/chroot/rlimits options, Shairport foreground stdout, local _raop._tcp resolve on 192.0.2.1:5000, real RTSP OPTIONS 200/CSeq/method checks, zero PCM assertion, bounded cleanup. Avahi pinned browse source verified parsable @ escaped as backslash-064, GetVersionString returns PACKAGE_STRING. Not independent peer wire discovery, no IPv6/privilege confinement validation, no ANNOUNCE/SETUP/RECORD/session test, no device action; CI pending, no local execution. B2-A open, C blocked. Historical branches not re-compared.


## 2026-12-03 — Native request origin context / offline autonomy reaffirmed

[Native request origin context](worklog/2026-12-03-b2-native-request-origin-context.md): operator reaffirms offline autonomy without intervention; manual CI run 47240859558 confirmed. Recovered and independently hashed libX2, FunctionService and XMB input modules matching prior accepted 0260 identities; full firmware ZIP not recovered this session. Actual ARM disassembly and literal/relocation mapping confirm native UI handler guards, runtime xMBar demander lookup, instance-based XAppBase startup caller identity, ASM target/conditional demander checks and result-handler queue. Separate requestor format belongs to a different branch; no fabricated caller or synthetic event. Supported AirPlay owner, event-loop integration, already-active handling and rollback remain unresolved. No physical discriminator, firmware change or PCM. Continue B2-A alongside receiver qualification.


## 2026-12-03 — Verified 0260 Drive backup and runtime startup correction

[Evidence](worklog/2026-12-03-0260-drive-backup-confirmed-and-runtime-option-fix.md): Operator placed canonical firmware in Frank AI Bridge root (folder 1hFz4gZWiFizj-qoQZITY3H0sZVI5k-4P), Drive file 1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr, named UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip (without _2). Downloaded full 107024599 bytes and locally computed SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb and MD5 223c624b712546838bfcd8bc58fad4a2, all ZIP member CRC checks pass. Exact accepted corrected 0260 identity independently confirmed; filename differs but hash authoritative, not superseded failed unsuffixed package. No device readback or flash. Backup recovery from Drive confirmed; keep original file unchanged. CI manual run 47240859558 at 1bdb1c42a910d2ce6d59e25852ecb2c29eb8e88b in progress at last check; delayed original push run 47240989471/job 144732203850 at ba39bf3c9a201e9f32d145132fc4377b68c6cfbf failed in runtime startup after integrated build. Downloaded artifact 15790959751 365307 bytes, locally verified SHA256 47232c036bb424b0461f2bd30998d7618268fa20b45f563e3e1f7c062c8a31ad and CRCs. runtime-avahi.log: unrecognized option no-chroot; configure output Enable chroot(): no; upstream pinned main.c registers option only under ENABLE_CHROOT. Corrected script at 1f5f48742b4fd63896b858ec33160733b4940033 removes only unavailable launch option and asserts configured chroot=no; exact readback/inverse comparison. No versions or isolation gates changed, no physical action. Retry CI not yet confirmed. No deployment acceptance, B2 remains open.


## 2026-12-03 — isolated Avahi account prerequisite correction

[Evidence](worklog/2026-12-03-runtime-avahi-private-account-fix.md): Runs 47240859558 (manual #3), 47242056033 (delayed push #5), 47242712978 (#6 at 1f5f48742b4fd63896b858ec33160733b4940033) all failed at isolated Avahi startup after passing integrated static ARMv6 Shairport version probe, D-Bus roundtrip, Avahi poll/TXT. Reviewed each job log (144731779766,144735218995,144737196894). #3/#5 predate option fix; #6 passed chroot config guard and actual launch then failed. Downloaded #6 artifact 15791574585, 365231 bytes, independently SHA256 9481c795915100eb0e37db5793ce4d9c04d97619bb8c975c79b1b4f4ddb6ab48 matches provider, all ZIP CRCs pass. runtime-avahi.log exactly Failed to find user 'avahi'. Private D-Bus reports ServiceUnknown downstream. Pinned Avahi main.c make_runtime_dir() resolves configured user/group unconditionally before drop_root branch. Fix b1fd90d0bc960c36b7c5286424ac9f3485567608 provides missing noncolliding Avahi user/group via private mount-namespace bind-mounted temporary copies of passwd/group, verifies getent, unmounts and removes on cleanup; no host account file edits, no account data in artifacts. Explicit per-PID fail-fast replaces misleading multi-PID kill return; print bounded service logs on failure. Readback exact; no local namespace execution, CI pending. Existing lab-only no-drop-root/no-rlimits, IPv4, private bus, no PCM and no external LAN retained; actual production privilege separation not qualified. No downgrades, B2-A open and C blocked. No firmware/device action.


## 2026-12-03 — Avahi startup PASS / receiver SIGSEGV diagnostic

[Evidence](worklog/2026-12-03-runtime-shairport-sigsegv-diagnostic.md): CI #7 run 47245447661/job 144747433750 at b1fd90d0bc960c36b7c5286424ac9f3485567608 failed after private accounts and D-Bus/Avahi startup succeeded: Avahi 0.9-rc5 joined multicast on franklab0 IPv4 192.0.2.1, server startup complete, private GetVersionString returned avahi 0.9-rc5. Shairport Classic initialized stdout/Avahi/FFmpeg decoder_in_use 4, effective no interruption/60-second timeout/10-second activity timeout and RTSP port 5000. Latest log before target SIGSEGV is rtsp.c:4442 binding listener to 192.0.2.1; RTSP OPTIONS and RAOP registration not proved. Artifact 15793652099 367873 bytes, downloaded and independently SHA256 8894d0fd1ae11b04209bdea33a4d151b63da2e8f00b78b9983f01f3a53c60480 verified, ZIP CRCs pass. Exact upstream rtsp.c 4414-4534 reviewed: getaddrinfo, socket/bind/listen, realloc, freeaddrinfo, build_bonjour_strings, mdns_register follow last logged line; thread context inspected in common.c. No causal function confirmed, no upstream patch or version change. Added QEMU syscall tracing, target core confined to temporary LAB, GDB multiarch thread backtrace/registers/PC disassembly/symbol diagnostics; if no core and receiver dead with services alive, bounded replay under private GDB stub, preserving original failure status and no raw core upload. Metadata pipe now scoped to LAB using verified upstream env expansion and metadata.pipe_name. Script commit 4fd61c203c81d7bd673abdef38a9c89e223a5da5, debugger host dependency commit ff21597c12ec2fd5b4479da4d75b361f7a277dd8, both exact readback. Two push events may occur; only latter includes debugger dependency. No local QEMU/GDB available, diagnostic capture not yet tested. No device action or PCM admission; B2-A open and C blocked.


## 2026-12-03 — early RTSP NULL entry group diagnosis and fix

[Evidence](worklog/2026-12-03-runtime-avahi-null-group-fix.md): CI #9 run 47246994524/job 144752681854 at ff21597c12ec2fd5b4479da4d75b361f7a277dd8 failed after actual RTSP accept/read (OPTIONS CSeq 1); target core backtrace identified avahi_entry_group_update_service_txt_strlst(group=0x0) at entrygroup.c:654, PC 0x110d88 ldr r10,[r6,#12] with r6=0, SIGSEGV si_addr=0x0000000c. Call chain get_play_lock rtsp.c:383 from rtsp_listen_loop:4733 -> avahi_update mdns_avahi.c:453 -> Avahi. Corrects earlier ambiguous listener startup localization: listener accepts TCP, crash occurs on early connection before entry group exists. No completed RTSP response or RAOP resolution. Artifact 15795126069 374402 bytes downloaded, independent sha256 a227208b4bff31d44269a873c37e87d0cd2dd1d488293dd873b189da90e3b6ef and all CRCs verified in container. Reviewed exact 5.6.3 mdns_avahi.c: avahi_register starts threaded poll with AVAHI_CLIENT_NO_FAIL; client callback creates group when RUNNING, deregister_service clears group on disconnect; avahi_update rebuilds cached lists then calls update unconditionally under poll lock; register_service consumes cached lists. Also inspected upstream master file (blob cdf8027c7e5b7c0b081c82a539566235b2d70d5c), same unguarded implementation; no claim about all upstream issues. Narrow experimental source patch applied at build time at d8a835f5b03f764337d047851f73faba488cb407: guard both primary and secondary TXT update calls on nonnull group under existing lock, preserve cached newest lists and log deferral, no changed session policy, no wait/sleep workaround or downgraded components. Exact pinned source preimages checked independently; record unified diff, require only mdns/mdns_avahi.c changed and compare diff after build. Same early RTSP then browse and zero PCM acceptance test unchanged; if race not hit, pass alone is not proof of null branch. Need explicit deferral marker or dedicated delayed-registration regression and reconnect behavior before promotion. No local target compilation, no device/firmware action. B2-A open, C blocked.


## 2026-12-03 — isolated startup PASS; Avahi reconnect regression prepared

[Evidence](worklog/2026-12-03-runtime-null-group-pass-reconnect-prepared.md): CI #10 run 47247983671/job 144756065088 SUCCESS at d8a835f5b03f764337d047851f73faba488cb407. Downloaded artifact 15792569536 (380978 bytes), independent SHA256 a8a035baf423eeec0900850cbbbf613344e0dc43db92a773386f07354aed2224 matches provider; all ZIP CRCs pass. Actual runtime log contains TWO primary TXT deferral messages before entry group creation, then distinct hostname publication; confirms formerly crashing null-group path exercised and later registration. RTSP/1.0 200 OK CSeq 1 with ANNOUNCE/SETUP/RECORD among Public methods, local Avahi resolved 55217675CD63@Frank-Lab _raop._tcp to shairport-192-0-2-1-5000.local/192.0.2.1:5000, advertised 16-bit stereo/44100; PCM capture 0 bytes. Version 5.6.3-dirty-FFmpeg-libdaemon-mbedTLS-Avahi-stdout-metadata-sysconfdir:/usr/local/etc reflects scoped patch, reported executable SHA256 6f4ea9d00369b747eeb668cf0f465a5aea7f532a9ae092d989131c7e0a39e1b4 (binary not included/rehashed). Effective no interruption/60s/10s retained; statistics still off in this scoped startup test, not full D-027 qualification. End-of-log warning about replacement Avahi client during concurrent service cleanup not independently accepted as normal recovery. Prepared explicit daemon-only outage/restart regression at eebf75d672d7e24ff8bc7075fed82ec3bfec17b6: retain startup PASS marker, stop private Avahi with D-Bus and receiver intact, prove name owner absent plus disconnect callback, require fresh TXT deferral count increase and RTSP OPTIONS during outage, restart Avahi, require local RAOP resolution and OPTIONS with original receiver PID, zero PCM throughout. Exact source readback, no local runtime execution; CI pending. No upstream patch changes in this round. No independent peer wire discovery, authenticated session, legacy Sony kernel, production privilege/resource or physical acceptance. B2-A open, C blocked, firmware unchanged.


## 2026-12-03 — Avahi outage recovery PASS; independent peer prepared

[Evidence](worklog/2026-12-03-runtime-avahi-recovery-pass-peer-prepared.md): CI #11 run 47248820018/job 144758922480 SUCCESS at eebf75d672d7e24ff8bc7075fed82ec3bfec17b6, all steps success. Downloaded artifact 15796945554, 391201 bytes; locally computed SHA256 e35b7aedb3512618b80ea3e58a31c81da8bd754c800b3d27cd6776fa17f195de matches provider, ZIP testzip() returned None. Independently read runtime-result, runtime-reconnect-result, bus-down boolean false, deferral count 2 -> 4, three OPTIONS 200 OK CSeq 1, same instance BEEF502CF881@Frank-Lab with matching SRV host shairport-192-0-2-1-5000.local/192.0.2.1:5000 and TXT 16-bit stereo/44100 before and after restart, two PCM counts 0. Original receiver PID retained by CI assertions. Reported patched binary 8370960 bytes SHA256 d4300d6e9a7a71f78263e2195bed7dd52a3761ed5f83ff0755edb8a8e8b23504 (binary absent from artifact, not independently hashed). Scope: private Avahi outage/reconnect, no actual sender audio or separate wire peer yet. Prepared cursor 2e3128e5b8215ddc2fc4fd13af1d0a59dd1e1fbe; extension 7cbd5237871fd20fee516a369d80d7e1acbc2b16 retains entire original local test, moves existing veth peer to a second unnamed network namespace, verifies both namespaces differ from host/no default route, uses Python stdlib UDP multicast query and DNS compression parser without Avahi client or D-Bus access, requires PTR/SRV/TXT/A from 192.0.2.1:5353, exact advertised service/format/address/port, connects from 192.0.2.2 using resolved endpoint and requires OPTIONS 200, zero PCM and live original processes. Includes compressed-name sanity assertion; exact connector readback and original prefix comparison, not locally executed or syntax-tested. No upstream/version changes. No claim of actual independent peer success until CI. IPv6, real sender session, actual old Sony kernel/resource and privilege qualification pending; native B2-A/B2-B remain open; C blocked; no device actions. Historical named refs not re-compared.


## 2026-12-03 — independent peer PASS; control lifecycle prepared

[Evidence](worklog/2026-12-03-runtime-peer-pass-control-prepared.md): CI #12 run 47251183534/job 144767007726 SUCCESS at 7cbd5237871fd20fee516a369d80d7e1acbc2b16. Artifact 15802881122 downloaded 395569 bytes, local SHA256 be5dfb76831ab7f7a841f5a822e2717341378caf523e8c88052388c57756171f matches provider; ZIP testzip() None. Read actual runtime-peer-wire.txt: independent PTR 2c1dbcf5c019@frank-lab._raop._tcp.local, SRV shairport-192-0-2-1-5000.local:5000, A 192.0.2.1, TXT ch=2 ss=16 sr=44100 fv=5.6.3-dirty, peer OPTIONS RTSP 200 CSeq 1, Public includes ANNOUNCE/SETUP/RECORD. Local startup and recovery PASS again, deferral count 2->4, all three PCM counters 0. Binary reported 8370960 bytes SHA256 78d9e24f3da3f20884361ed4ee3f15aa9c7387794c7bb1ef1d7814b1724569e1, not independently hashed (not shipped). PREPARED cursor 875d2247edeb9683cb22e2de3474a40e0a582047. Reviewed exact upstream 5.6.3 rtsp.c 2281-2311, 3084-3190, 3449-3675, 4584-4650 and rtp.c rtp_setup, shairport.c diagnostics.statistics. Next test commit 6b2c42d5ffe443ecf14cc008f627da5f97d0c1c3 preserves earlier acceptance plus enables diagnostics.statistics=yes and requires effective status 1. Two distinct peer IPs .2/.3 on isolated veth, bounded control OPTIONS/ALAC SDP ANNOUNCE/UDP SETUP, verify three newly bound receiver UDP ports in /proc/PID/net/udp, contender rejected (EOF/reset/error response) while owner remains responsive, TEARDOWN 200 and ports released, reverse roles, no RECORD or RTP media, PCM remains zero. This is unencrypted control-only negotiation, not authenticated or actual playback; second client same peer namespace, not physical devices. Exact script readback and original prefix comparison. No local runtime or syntax execution, CI pending; unchanged upstream patch/pins, no Sony action. Legacy kernel/production privilege/resources/full sender and Sony B2-A/B2-B pending, C blocked. Historical named refs not re-compared.


## 2026-12-04 — Classic control lifecycle PASS; FIN/RST regression prepared

[Evidence](worklog/2026-12-04-runtime-control-pass-disconnect-prepared.md): 2026-12-04. CI #13 run 47252032182/job 144769952827 SUCCESS at 6b2c42d5ffe443ecf14cc008f627da5f97d0c1c3, all steps success. Downloaded artifact 15801886624, 397260 bytes, independently computed SHA256 f36ead01b93025df081f93dd8d182cc9933842443b71a3daf0d3285beaca87c3 matches provider; ZIP testzip() None. Actual runtime-control-lifecycle.txt: owners 192.0.2.2 then .3, both OPTIONS/ANNOUNCE/SETUP/OPTIONS/TEARDOWN 200, each contender refused, ports 6001/6002/6003 present then absent (observed via /proc receiver namespace), same receiver alive; all four PCM counters zero. Actual log confirms statistics status 1, no interruption, 60s session timeout, 10s active timeout, two refusal log messages. Previous startup/Avahi recovery/independent wire regressions PASS. Reported executable 8370960 bytes SHA256 bb28c859694a3f41388cfc9f9cd656b8349a2c88aac83db3b658776f222e2880 (binary absent, not independently hashed). Historical refs checked unchanged. Consolidated overgrown live cursor (66k characters) with immutable link to prior complete state a0ec3410184a2ef4bfd87ffce6f61edf5dfb3194, PREPARED commit 8a744cb9472a6e7a5a19d55844a6c364c5e322a9 exact readback. Exact pinned upstream rtsp.c lines 653/660, 4048-4139, 4388 show channel closure/read-error distinction, cleanup socket close and lock release. New test 0e8b78c1c74ae511dedac8c95059b51b557665a2 extends same cycle helper with FIN (shutdown write, require EOF), RST (SO_LINGER 1/0, close), each after ALAC ANNOUNCE/SETUP and competitor rejection; requires port release and next owner admission, then clean final cycle. Original two clean cycles retained; exact readback and inverse transformation matches prior script. No local execution; CI pending. Scope controlled TCP close/reset, not packet blackhole or measured timeout; no RECORD/RTP/PCM, no product patch or version change. B2 native source origin/event loop and HOME completion remain open; C blocked; actual legacy kernel, crypto and production qualification pending. No physical action.


## 2026-12-04 — FIN/RST recovery PASS; native B2 interface ownership traced

[Receiver evidence](worklog/2026-12-04-runtime-fin-rst-pass.md): CI #14 run 47329602373/job 145029540758 SUCCESS at 0e8b78c1c74ae511dedac8c95059b51b557665a2. Downloaded artifact 15838677564, SHA256 71a539cc61d6177955c49a10afe59006b756079b279a78b5a5e1e80463243038 independently matches provider, CRC PASS. Five control cycles, clean TEARDOWN plus FIN/RST without TEARDOWN, exclusive owner preserved, three UDP ports released each time, new session admitted, zero PCM. No blackhole/timeout, crypto, playback or device acceptance. [Native reverse evidence](worklog/2026-12-04-b2-native-interface-loop-ownership.md): exact reference modules rehashed; XMB input's ASM, framework and message dependencies explicitly loaded by XRelBase::LoadDll into initialized object fields. FunctionService initializes its state machine, registers handlers and Update in main-loop slot 0, and unregisters before singleton deletion; libX2 dispatch path and actual thread-ID comparison verified by ARM instructions and relocation mappings. This is native context provenance, not a proved receiver-side requester, cross-thread adapter or effective completion barrier. B2-A/B2-B remain open, C blocked. Next: encrypted control qualification and continued native message producer/dispatcher reverse; no new technical build triggered by this documentation-only checkpoint.


## 2026-12-04 — Classic RSA control qualification prepared

[Evidence](worklog/2026-12-04-runtime-classic-rsa-control-prepared.md): 2026-12-04. Base 5c30b752986dd496e77012cee2a6124b525b5aed, CI #14 PASS already documented. Read exact pinned Shairport 5.6.3 common.c Mbed TLS >=4 RSA branch (PSA raw PKCS1 v1.5 sign, RSA-OAEP SHA1 decrypt) and rtsp.c challenge/ANNOUNCE path, current integrated workflow and test. PREPARED cursor 5f75151291ed46242469383e8ab0093d71726dc1 exact readback. Technical commit b169109a74ce7159e1f5f8cc2939d4d0aa6721da extends existing zero-PCM regression script, retaining all prior cycles. Host OpenSSL derives temporary public key via pipe from exact checked-out upstream source (no private key copied to repo, output or artifact); records public key DER digest and tool version. Independent peer uses advertised RAOP prefix from received PTR and actual receiver IP to verify exact challenge payload: fresh 16-byte challenge, IPv4 address, six-byte prefix, zero padding to 32 bytes. Verifies signature length and public-key recovery, not just presence of Apple-Response. Uses OpenSSL RSA-OAEP/SHA1 wrapped random lab AES key with 16-byte IV; requires negative 15-byte plaintext key 456 and no UDP allocation, closes rejected session, then admits fresh owner and requires valid encrypted ANNOUNCE/SETUP/OPTIONS/TEARDOWN, contender refused, ports released and zero PCM. Monotonic CSeq in new cycle; asserts no PSA RSA or private-key parse error in receiver log. Local independent OpenSSL 3.5.5 smoke with newly generated temporary RSA-2048 key passed raw PKCS1 sign/verifyrecover and OAEP SHA1 encrypt/decrypt command syntax; private fixture removed. This does not execute pinned ARM receiver or prove PSA integration; CI required. Script exact readback verified; no local full script execution. Host OpenSSL CLI expected on ubuntu-24.04 runner, preflight records version; not a target dependency. No source or component version change, no RECORD/RTP/media, no proof of sender identity, security of shared Classic key, encrypted media decode or physical acceptance. Historical branches not rechecked this batch. B2 native origin/completion and HOME remain open, C blocked.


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


## 2026-12-04 — Linux 2.6.35 ARMv6 guest CI SUCCESS; receiver native version qualification prepared

[Evidence](worklog/2026-12-04-linux2635-guest-pass-receiver-version-prepared.md): guest #7 47341369364/job 145069783456 SUCCESS at 5f4402def71ace0c65cf433c67e8976e19d16ed8, actual boot/ARMv6 ABI/ENOSYS/child-zero and acknowledged QMP exit. Artifact 15847010182 SHA256 f6305d7c4551c87a9d5f9337ab6b727b2883d00a302f7702888ec7ed35d39b72 independently verified, CRC PASS. Candidate d40232bdba801509eb336b0c5905fea133829b42 extends integrated workflow after original runtime checks with proven reference kernel build, identical binary copy/hash, native --version fork/exec/exit and exact host-version match. No NIC/daemon/PCM in legacy guest, CI pending. Standalone workflow unchanged. Not Sony device proof or full receiver startup on legacy kernel. B2 open C blocked.


## 2026-12-04 — Integrated receiver native Linux 2.6.35 ARMv6 version PASS

[Verified evidence](worklog/2026-12-04-linux2635-native-receiver-version-pass.md): integrated #16 47342230728/job 145072720937 SUCCESS, seven consecutive greens #10–16. Artifact 15845742629 SHA256 b100f2366a7d46d438b27850633f1270f37bbad379bd533299559eeb198dcc5f independently verified, CRC PASS. Actual armv6l 2.6.35-frank-lab guest, ENOSYS fallback, ABI probe PASS, exact Shairport 5.6.3 version and child exit 0, QMP controlled exit PASS. Integrated/copy SHA256 644de9dad99b2eae2000147c3fd9c429fdc276365f55e18c1b1e72ba5f6791a5, binary not independently rehashed. All prior isolated control regressions PASS, four zero PCM counters. Version-only on legacy kernel, not daemon startup or Sony deployment. Next actual legacy daemon/control and resource/privilege qualification. B2 open, C blocked. No further CI or physical action in this status batch.


## 2026-12-04 — native Linux 2.6.35 service startup/control prepared

[Evidence and scope](worklog/2026-12-04-linux2635-native-service-runtime-prepared.md): candidate cadef6d8f99812506f4e64955fcd4c2de97b7fdf adds guest native C harness (9938fe5fbe7e86e1d6074b6554f84f70fbbc5090), local dummy0 with no NIC, exact service binary copies/hash, D-Bus/Avahi reply, local RAOP resolution, RTSP OPTIONS, process observations/cleanup and zero PCM requirements. Existing green regressions preserved, standalone guest unchanged. Root-only lab, not independent wire or physical resource/privilege qualification; no local execution, CI pending. B2 open C blocked.


## 2026-12-04 — Native legacy services PASS; session lifecycle prepared

[Evidence](worklog/2026-12-04-linux2635-native-services-pass-session-prepared.md): integrated #17 47345096658/job 145082586872 SUCCESS; artifact 15845804182 SHA256 c86738ec3aad871b3001b244e4b28315fedcf57d89dea1003232352c62fcdefa independently verified, CRC PASS. Native 2.6.35 ARMv6 D-Bus/Avahi/Shairport startup, local RAOP, OPTIONS200, three service exit statuses zero, PCM0 and QMP exit PASS. Idle RSS observations 680/648/1028 KiB, threads 1/1/6, not peak/physical resource proof. SO_REUSEPORT unavailable but local startup succeeds. Candidate 8fb8156c91a9a73f8aeee13518f56272894a7f6d adds five native local zero-PCM ownership/control cycles and UDP release including FIN/RST; CI #18 47370526392 pending. No independent legacy wire/crypto or privilege acceptance. B2 open C blocked.


## 2026-12-04 — Native legacy session lifecycle PASS; Avahi recovery prepared

[Evidence](worklog/2026-12-04-linux2635-native-sessions-pass-avahi-recovery-prepared.md): integrated #18 47370526392/job 145171866444 SUCCESS; artifact 15860061805 independently SHA256 e28ecaf8eec1c958832ea5f8b7142380cecf39575579e98e157b6ec05887af07, ZIP CRC PASS. Five native local cycles, contender exclusion, UDP 6001–6003 release and subsequent admission including FIN/RST, PCM0, service stop status0, QMP PASS. Receiver RSS 1028->1040 KiB, VmSize and threads unchanged (not peak/leak/physical proof). Candidate 30a2b0c52f80953e1ac3d34b1521ecfd2c1b232f (source 0e0544242661260ebacc3a0a8677fd49f0d4e622) adds native Avahi recovery, same receiver and bus, OPTIONS/TXT deferral during outage, local RAOP and fresh session after restart. Staged two commits then verified non-force fast-forward to main; CI pending. No local execution or device action. B2 open C blocked.

## 2026-12-04 — IFCON provider readback is an input-buffer observation

[Static evidence](worklog/2026-12-04-b2-ifcon-provider-input-buffer.md). Recovered/rehashed stock bdpdrv.ko. Normal handle component 0x187 matches IFCON descriptor and GET callback. Resource 0x113 checks capacity >=4, sets returned size 4 and reads input-buffer byte +0x43; command getter reads +0x6b. No fresh physical query/correlation. Hardware ISR writes input bytes and signals native processing; model-dependent shadows and event counter changes identified. Exact accepted module/target branch/fresh-frame correlation still pending. Demote direct GET to additional buffer observation, not independent physical commit. Next authorized app origin, native failure/manual override and target completion; B2-A/B2-B open C blocked. No new CI, hardware, firmware changes or PCM.

## 2026-12-04 — IFCON outbound queue and target-only static no-op

[Static evidence](worklog/2026-12-04-b2-ifcon-outbound-queue-dispatch.md). Rehashed actual stock ELF/module. Target resource dispatch reaches message type whose normal queue-table entry only returns; separate SYSCON status/factor/reply paths modify output fields. ifcon_send_msg discards queue-send return, provider branches return zero. Historical full rootfs audit supports driver preservation, not fresh accepted comparison. Target-only route stays closed; no direct setter combination, no physical discriminator. Next legitimate native requester, manual override and source/cleanup completion. B2-A/B2-B open C blocked. No CI, hardware, firmware or PCM.

## 2026-12-04 — Native PARTY app-change notification and worker path

[Static evidence](worklog/2026-12-04-b2-party-native-app-change-worker.md). Recovered/rehashed stock xRendererActivator, xParty and xMediaRendererAdaptor. Actual framework app-change registration -> xParty interface +0x50 -> conditional native command 11 -> worker dispatch -> listener stop/cleanup candidate; app 14 has distinct no-stop classification, same-app source change remains unresolved. Native DMR listener transport entry separate from app-origin start, not authorized AUDIO acquisition. Worker instance binding, original notification producer, network player callback/app identity and actual cleanup completion pending. New modules stock-only pending exact accepted comparison. B2-A/B2-B open C blocked. No new CI, hardware, firmware or PCM.

## 2026-12-04 — Same-player cleanup distinction and host ownership oracle

[Static and executable evidence](worklog/2026-12-04-b2-same-player-cleanup-and-session-oracle.md). Actual rehash/disassembly: input refresh normalizes old media to 25/27, PARTY-specific uninit in audio stop gated on media29; full-stop negative logged, resource release/uninit/engine end negatives checked in audio stop. Native party stop wrapper sends message, not completion; xParty RegistCbkFunctionChg loads Info stub, not function-change observer. Separate service stop and listener stop. Added host-only session-generation acceptance oracle, 7 tests PASS including 4096 four-event sequences after manual revocation; exact local blob and connector readback match. Abstract correlated events, not native proof or product code. New stock analysis pending accepted comparison, legitimate requester, actual manual source-loss and cleanup still open. B2-A/B2-B open C blocked. No manual CI dispatch, hardware, PCM or firmware changes.

## 2026-12-04 — Native application registration and ownership oracle hardening

[Evidence](worklog/2026-12-04-b2-native-app-registration-and-oracle-hardening.md). Actual rehashed libX2: native SettingsAppItem uses ASM registration/unregistration; generated IDs and ASC/system-manager paths distinct; regular-target startup can replace ASC demander with -1, so dynamic registration is not yet a legitimate AUDIO requester. Exact previous host oracle reexecuted 7/7, two additional traces expose late-first-confirmation HOME and disagreement/reacquisition flaws; conservative fixes and post-cleanup agreement regression 10/10 PASS, 4096 post-revocation sequences. Exact local blob c9298cdc5a6f150664d09cd4ee8a2a8a0cb9a997 equals committed readback. Abstract tests only, real source observation freshness, tag provenance and dispatch atomicity unresolved. B2-A/B2-B open C blocked; no physical action, firmware, PCM or manual CI dispatch.

## 2026-12-04 — Frank 12 close / Frank 13 resume readiness

Receiver control laboratory qualification: CI #31 run 47401051647, exact technical commit f8e002333b3d92c3fa274363e4dc2024e8ab9f3b, five jobs SUCCESS (rechecked at migration). Scope: ARMv6 static Shairport 5.6.3, Linux 2.6.35 reference QEMU guest, native services, RSA control, session isolation/UDP cleanup, independent Ethernet discovery, bounded resources and restricted receiver; zero PCM. Not production or physical acceptance. Subsequent host-only oracle revision 5fdbd1a56b580e5c19d5f3320ce20ad46df4e194 has no push workflow run; recorded local 10/10 PASS, including 4096 abstract event sequences. Exact committed blob c9298cdc5a6f150664d09cd4ee8a2a8a0cb9a997 rechecked. See [latest oracle and registration evidence](worklog/2026-12-04-b2-native-app-registration-and-oracle-hardening.md).

B2-A remains open: native framework queue, ASM admission, FunctionService active-input branch, XIF/RM/IFCON paths mapped; original network renderer shows genuine software-origin startup, but legitimate AirPlay-to-AUDIO requester and effective physical completion are unproved. Dynamic ASC registration is not a grant of system-managed requester identity. Target-only route normal IFCON dispatcher no-op in stock code; playback-only route still closed. Direct IFCON GET reads driver buffer, not fresh physical query. B2-B remains open: PARTY app-change worker and native HOME path mapped, but same-app source changes cannot rely on app-ID notification and lower resource release/actual HOME completion unproved. No synthetic keys, fabricated IDs, raw setters, direct state writes or competing playback owner. Manual source/HOME wins; stale sessions may not reclaim source or issue HOME. Gate C blocked; 0261 reserved. See [live cursor](CHAT_HANDOFF.md) for exact next discriminants and linked worklogs.

Canonical corrected firmware backup: [Drive file](https://drive.google.com/file/d/1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr/view), named UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip in Drive (operator's recovered original _2.zip). Size 107024599, SHA256 a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb confirmed in [previous full-download verification](worklog/2026-12-03-0260-drive-backup-confirmed-and-runtime-option-fix.md); folder metadata rechecked at migration, no new full download/hash. Hash, not filename, distinguishes failed unsuffixed package. Exact accepted comparison of newly traced stock modules remains pending, not a missing-backup blocker. Historical refs rechecked unchanged. No device action or firmware changes. Previous live cursor preserved immutably at [Frank 12 final engineering checkpoint](https://github.com/Allukardh/FrankenSony-Build-Lab/blob/8ef3ca478cbcc13611ee5cadf3334560b126c60d/docs/CHAT_HANDOFF.md).

## 2026-12-04 — Frank 13 exact accepted extraction and descriptor boundary

[Detailed evidence](worklog/2026-12-04-frank13-accepted-image-and-native-descriptor-boundary.md). Fresh full Drive backup download locally rehashed (SHA256/MD5/CRC and decoded 4.bin/rootfs/kernel all canonical); eight X2 modules exactly match recorded hashes, including xParty, xRendererActivator, xMediaRendererAdaptor and xMraPlugin. Exact accepted hsinchuReg.xdb linked records corroborate packaged default MINT-X/xMRA/PluginName -> xMINT/xMraPlugin (not live runtime selection). Exact libX2 shows system-manager dynamic registration copies 348-byte xAppEntry; GetAppEntry includes dynamic records, GetAppEntryData scans only static 368-byte descriptors. GetRequestorID uses the latter and immediately reads policy field +0x164. Registration is not full descriptor admission. No legitimate AirPlay source seam yet; B2-A/B2-B open, C blocked. CI #31 exact technical SHA five jobs rechecked; no new code/CI or hardware action.

## 2026-12-04 — Accepted native source-event and service admission boundary

[Detailed evidence](worklog/2026-12-04-b2-accepted-native-source-event-boundary.md). Exact accepted bdpdrv.ko and rm.ko match prior stock hashes. Exact accepted CEvent constructor registers separate legacy function_changed, IFCON status and factor-command callbacks; singleton lower registrations must not be replaced. Verified native IFCON status event 0x00410002 through server and libX2 observer dispatch with status/result but no app/session/freshness fields; distinct legacy 0x00370002 event has uncertain ordinary-source coverage. Existing FunctionService IFCON status handler log-only, factor command enters state machine. FunctionService exported interface is four-byte BSS object, not demonstrated public source-command table. Native IFCON observer candidate for same-app loss; delivery/threading, correlation, legitimate software-origin admission, cleanup and physical completion remain unproved. B2-A/B2-B open, C blocked; no new CI, device action or firmware changes.

## 2026-12-05 — Native observer lifetime and PARTY transport stop boundary

[Detailed static evidence](worklog/2026-12-05-b2-native-observer-lifetime-and-party-transport-stop.md). Exact accepted libX2/xParty rehashed. IFCON observer attach/detach is one pointer per stub instance; async registration/clear not server confirmation or callback drain. Native GetIF factory allocates independent stub; server fanout still unproved. Client callback pump and finalization lock traced; actual scheduler/thread identity pending. PXPORT stop checks bounded control/data/player state acknowledgments, may partially fail and does not require buffer drain on timeout; ListenerExitCmn/ListenerStopTransport discard lower result. Separate destroy is service-level, not per-session. Need session-owned release, not zero persistent service resources; no observed leak. B2-A/B2-B OPEN, C BLOCKED. No code/CI or physical action.

## 2026-12-05 — Native event fanout and session resource boundary

[Detailed evidence](worklog/2026-12-05-b2-native-event-fanout-and-session-resource-boundary.md). Exact accepted firmware re-extracted locally. IFCON status event uses mode2 native broadcastToClient with per-client selector33 state; server list and observer-state allocation/SetState/GetState verified. Actual wire registration, scheduling and delivery remain pending. PARTY ctrl/data worker active-loop exits call libc close before idle state acknowledgment, but discard close result; PXPORT_dsp_close only resets internal 44.1kHz parameters. Native SCC uninit follows distinct checked handle/RM route; provider/audio release still pending. No observed leak or physical proof. B2-A/B2-B OPEN, C BLOCKED; no firmware/CI/device changes.

## 2026-12-05 — PARTY AudioIn buffer lifetime and HOME ordering

[Exact accepted driver evidence](worklog/2026-12-05-b2-party-audioin-buffer-and-home-order.md). Reproduced interrupted analysis: listener buffer allocation 128 KiB, off-state prerequisite, free and control-object destruction order; separate singer DSP path. SCC PARTY uninit provider dispatch verified; AudioIn provider calls buffer release and queues task delete, no join proof. Native high-level media29 stop orders release -> PARTY uninit -> engine end; PBMG-to-AudioIn link pending. HOME can queue internal stop rather than wait; distinguish pre-HOME quiescence from post-HOME actual native resource release, no canonical change or oracle change. No measured leak or physical closure. B2-A/B2-B OPEN, C BLOCKED. No code/CI/device changes.

## 2026-12-05 — PBMG release acknowledgment and AudioIn task exit

[Detailed evidence](worklog/2026-12-05-b2-pbmg-release-ack-and-audioin-task-exit.md). Exact accepted bdpprog/bdpdrv rehashed. UOP2 uses native per-engine semaphore/result acknowledgment; result event checks queue-head completion and UOP identity. Internal stop message22 now mapped to serialized playback consumer, which ignores lower stop result. Driver command255 termination path clears active flag, deletes queue/semaphore and exits thread; producer success is enqueue only, error paths distinct. Concrete PARTY manager-to-AudioIn release binding and completion vs HOME resume remain pending. No new CI/device action/code or gate closure; B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-05 — Concrete AudioIn engine binding and release boundary

[Detailed evidence](worklog/2026-12-05-b2-native-audioin-engine-binding-and-release.md). Exact accepted liblp.so recovered and hashed. Media25/28/29/30 native factory uses library1 interface32, registered x_audinmgr_get_if -> CreateAudinMediaManagerProxy. Media29 adds PARTY init before audio rebuild. UOP2 manager release virtual resolves AudioIn proxy, flag1 release differs from flag0 full uninit and SCC handle destruction; latter can mask close failure. MPC wrapper candidate state-dependent uninit/ack traced, actual resource-pointer binding and MPC-to-driver command completion pending. Shared playback engine not proof of authorized source admission. B2-A/B2-B OPEN, C BLOCKED. No CI/device/code changes.

## 2026-12-05 — AudioIn resource binding and MPC state acknowledgment

[Detailed evidence](worklog/2026-12-05-b2-audioin-resource-binding-and-mpc-state-ack.md). Exact accepted liblp re-extracted/rehashed. Concrete proxy -> manager+8 -> AudioInRes+4 -> AudioInMpcWrapper construction and release virtual binding confirmed. mrIntUnInit waits event2; actual instance-state callback signals event2 for expected128/current1. Native state publisher and callback dispatcher identified but actual notification registration/command1 consumer/driver task termination correlation unresolved. State acknowledgment is not task-exit proof. B2-A legitimate request remains critical; B2-A/B2-B OPEN, C BLOCKED. No CI, code or device changes.

## 2026-12-07 — Native DLNA local-input requester

[Detailed evidence](worklog/2026-12-07-b2a-native-dlna-local-input-requester.md). Exact accepted image re-extracted; 170 regular REL literal inventory. xMraPlugin local-renderer input path -> DlnaRenderer::OnActivate -> runtime PseudoInputPlayer target -> XAppBase own demander identity. SystemManager constructs startup provenance from actual descriptors, performs eight native permission checks before ExecuteFunctionChangeRequest; PseudoInputPlayer startup parser consumes native request metadata. New software-origin reference only, no AirPlay-owned requester or physical source completion yet. B2-A/B2-B OPEN, C BLOCKED. No code, CI, firmware or device action.

## 2026-12-07 — Native route registry and permission discriminator

Operator directs preservation and comparative selection of native alternatives (D-030). [Living registry](airplay/NATIVE_ROUTES.md) indexes acquisition/observation/teardown with stable IDs, evidence, scope, selection rationale and discriminants; closed failed scopes preserved, not runtime failover. [Static evidence](worklog/2026-12-07-b2-native-route-catalog-and-permission-discriminant.md): accepted libX2 re-extracted; parsed requester +0x64 distinct from previous context +0x68 and target; target14 not specially denied by inspected CheckPrev/Target branches but native player/closed-gate/shutdown checks remain; TransactionCreate uses RequestorEntry and static previous descriptor; transaction reload is deferred replay, not proven fresh init. Investigative priority A01 with A02/A03 complementary; no product seam chosen. B2-A/B2-B OPEN, C BLOCKED. No code, CI, firmware or device changes.

## 2026-12-07 — Static RequestorEntry policy and active application context

[Detailed evidence](worklog/2026-12-07-b2a-requestor-policy-table-and-active-context.md). Exact accepted modules rehashed. SystemManager embeds RequestorEntry and installs it in controller; read-only ten-record table (nine distinct keys) with conditional transaction policy, not dynamic app registry. Unknown key returns null; TransactionCreate dereferences without null check, so no invented category. A01 native AUDIO startup supplies category4; A03 local-input format omits requestor, defaults0 if no other option. Actual demander separate; no equivalence, no permission bypass. Previous application context from native CFamilyTreeGuide active/leaf ID, not physical source. Route registry updated A01–A05; selection provisional. B2-A/B2-B OPEN, C BLOCKED; no new CI, code, firmware or device action.

## 2026-12-07 — Native XIF callback pump and service activation dependency

[Exact accepted evidence](worklog/2026-12-07-b2-xstar-native-callback-pump-and-service-activation.md). xStarManager.rel registers XIF update slot0/301 and separate shutdown slot5/301, update tail-calls XIF controller pump; main-loop slot0 includes FunctionService, ASM and xFw, relative order not proved by numeric argument. Native ServiceActivator.rel declares FunctionService dependency only on SetDestIsFunctionSWFeatured nonzero, actual packaged descriptor spelling FunctonService/FunctionService. FunctionService destructor detaches and releases five stubs. A06 native loop registration gap closed statically; wire attach, lifetime, freshness and actual legitimate A01 software admission remain open. D-030 registry updated; no new route selection, gate closure, code/CI/firmware/device changes.

## 2026-12-07 — XIF server subscription and FunctionService export boundary

[Detailed evidence](worklog/2026-12-07-b2-xif-server-subscription-and-functionservice-export-boundary.md). Actual exact accepted bdpprog/libX2/FunctionService rehashed. Native server IFCON attach/detach handlers update per-client selector33, generic interface allocation creates client ID and record; remove checks ID/direction and releases observer state, failure abort path. Async send is not subscription ack or callback drain. A06 wire dispatcher gap closed statically. A01 dynsym defined exports restricted to module entry/flag/table; internal FunctionService methods local, no ordinary public command API. Feature predicate reads destination-dependent byte. A01 retained, A02/A03 parallel investigation; actual receiver admission, freshness and cleanup pending. B2-A/B2-B OPEN, C BLOCKED. No code/CI/firmware/device changes.

## 2026-12-07 — Native ASM result callback and same-player boundary

[Detailed evidence](worklog/2026-12-07-b2a-asm-result-callback-and-same-player-boundary.md). Retained accepted libX2 and three modules rehashed. Actual order interface 0x489f00 installed into SystemManager/transition controller; +0x34 maps native result callback, distinct from app interface. XAppBase callback variant carries own app identity/context, regular ASM route queues copied parameters/metadata; result pops head, invokes callback under ASM mutex, frees copy. Same-app state6 skips InitGui/Activate but can reach NotifyComplete and result callback without physical readback. A01/A02 remain complementary investigations; no qualified receiver identity or same-player source seam. A02 catalog updated. No new gates, code, CI, device action or PCM.

## 2026-12-07 — Native callback lifetime and pending request boundary

[Detailed evidence](worklog/2026-12-07-b2a-native-callback-lifetime-and-pending-request-boundary.md). Retained accepted modules rehashed. XAppBase InitDone registers actual ASMRequestResultEntry, stores holder; Exit unregisters before clearing interfaces; DlnaRenderer delegates to these paths. Unregister clears matching regular result holder and frees holder, not native transition cancellation. Suppressed callback skips opaque context destructor in inspected result path; potential orphan, not measured leak. Separate emu-result lifetime pending. A02/A03 catalog updated; no new same-player route or qualified AirPlay admission. No gates, code, CI, firmware, device actions or PCM changed.

## 2026-12-07 — Emulated result path and cross-generation acceptance oracle

[Evidence](worklog/2026-12-07-b2a-emulated-result-lifetime-and-cross-generation-oracle.md). Exact retained libX2 rehashed. Native xASM selector1 message registration and separately allocated emulated result wrappers mapped; regular-list unregister does not demonstrate queued wrapper drain, possible stale holder, not reproduced. New host-only [pending transition oracle](../diagnostics/offline/test_pending_transition_acceptance.py) 10/10 local PASS, 16807 no-terminal sequences; tested blob 9cfc0320b641b020cdbb9bf8c8caae00f4bcbaa0. Requires retired previous generation, independently verified terminal fact, current-epoch reconciliation and cleanup; no automatic fallback. Existing single-generation oracle unchanged. Abstract test, not native execution or physical source proof. A01/A02/A06 and B03 remain open, C blocked; no firmware/device actions or manual CI.

## 2026-12-07 — Request count, terminal order and router unregistration

[Detailed evidence](worklog/2026-12-07-b2a-request-count-terminal-order-and-router-unregister.md). Retained accepted libX2/FunctionService rehashed. GetRequestCount counts regular result list only. NotifyComplete invokes PostRequestResult before EndCurrentRequest clears active object; latter notifies system-manager state and may start next pending request. Native aggregate busy-state and conditional cross-thread router unregister synchronization mapped; same-thread return not wait, no full message drain/cancellation proof. Exact previous pending-transition oracle rerun 10/10 PASS, same blob. A02 catalog refined, no product route or gate closure. No firmware/device/PCM/new code/manual CI.

## 2026-12-07 — Diagnostic AudioIn reference and native source boundaries

[Detailed evidence](worklog/2026-12-07-b2a-diagnostic-audioin-reference-and-native-source-boundaries.md). Exact accepted bdpprog/libX2/FunctionService rehashed; bounded ARM direct branch scan and disassembly. A10 diagnostic AudioIn start/stop and actual diagnostic button callers identified, distinct ownership and direct lower operations, retained as reference only/excluded from product path. Accepted A01 status setter returns zero without checking lower calls; playback refresh checks stop/init/start negative results but not display return. Focus-specific FunctionService command branch is separate producer, downstream bridge unproved; event_function_changed_complete constant1. No new legitimate receiver admission or physical discriminator. B2-A/B2-B OPEN, C BLOCKED. No code/tests/CI/device changes.

## 2026-12-07 — MPC command1 and AWA release boundary

[Detailed evidence](worklog/2026-12-07-b2b-mpc-command1-and-awa-release-boundary.md). Exact accepted liblp/bdpdrv re-extracted and bdpprog rehashed. mrMPCSendCmd command1 uses synchronous command-result wait; _rMPC1PbCtrlIF normal handler maps command1 to vMPC1ProcSCmdInit, zero-length/state128 branch calls optional AWA destroy then publishes state1 (or skips absent AWA). AWA closes component68, distinct from AudioIn53/PARTY55; state1 is not PARTY driver task-exit proof. Instance binding/receive dispatch/result registration and actual lower release still pending. B03 refined; B2-A/B2-B OPEN, C BLOCKED. No code/tests/CI/firmware/device changes.

## 2026-12-07 — Native AudioIn MPC dispatch and state callback binding

[Detailed evidence](worklog/2026-12-07-b2b-audioin-mpc-dispatch-and-callback-binding.md). Fresh accepted ZIP/4.bin/BIT17 extraction and exact liblp/bdpprog/bdpdrv hashes. AudioIn content14/mode1 creation registers per-handle MPC1 control table, starts native worker consuming command center, normal dispatch through table+4; init parameter registers actual wrapper context and vMPCMsgCallback; msg1 mapping and base ctor callback slot now bound. Synchronous result event set before active request pointer cleared, distinct from state event. Normal admitted static chain mapped; physical execution, AudioIn53/PARTY55 driver termination/restart and HOME ordering pending. B03 refined; B2-A/B2-B OPEN, C BLOCKED. No code/tests/CI/device changes.

## 2026-12-07 — Driver restart and SCC close-result boundary

[Detailed evidence](worklog/2026-12-07-b2b-driver-restart-and-scc-close-result-boundary.md). Retained accepted liblp/bdpprog/bdpdrv rehashed. AudioIn driver flag clears before queue/semaphore deletion/thread exit; next init reuses global handles and retains thread output only on stack. Separate upper init byte also not task exit. Component53 getter table contains no demonstrated exit getter. Native snk_MainDisp SCC group destructor bound through handle_alloc/free; grouped rm_close errors logged/ignored, common success, manager pointer cleared. Group not proven component53. Actual upper serialization/driver exit and media parameter uninit producer remain pending; no observed race or native execution. B03 refined; all routes retained. No code/tests/CI/firmware/device changes. B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — AIH component53 lifecycle producer

[Detailed evidence](worklog/2026-12-07-b2b-aih-component53-init-uninit-and-close.md). Retained accepted liblp/bdpprog/bdpdrv rehashed. Native AIH worker identified via log and queue dispatch: component53 opens into connection+0x3c, resource0x104 initializes, disconnect requests0x103 then closes same handle; matching driver endpoints return zero without driver task-exit proof. AIH disconnect tail may notify CM event4 after logged close errors. Distinct splitter360. Upper CM indirect handler and actual media29 binding, event4 consumer and driver exit remain unresolved. B03 refined, all 16 routes retained, B2-A/B2-B OPEN, C BLOCKED. No code/tests/CI/firmware/device changes.

## 2026-12-07 — AIH CM disconnect event binding

[Detailed evidence](worklog/2026-12-07-b2b-aih-cm-disconnect-event-binding.md). Retained accepted modules rehashed. Actual AIH handler table/name, queued disconnect returning condition7, CM event4 callback before optional pipe close and handle free. MPC content14 normal branch passes vMPCConnNfyFct; event4 sets mask4 on tag event group. Separate local teardown routine waits mask4 but may continue after wait error; actual caller/tag identity pending. Media29 maps AIH type3, intermediate parameter binding to component53 pending. Not driver-exit proof. B03 refined, all routes retained; no code/tests/CI/device changes. B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — PARTY media parameter and MPC unset dispatch

[Detailed evidence](worklog/2026-12-07-b2b-party-media-parameter-and-unset-dispatch.md). Retained accepted liblp/bdpprog/bdpdrv rehashed. Wrapper media29 maps word3 at parameter+0x290; content14 handler passes it to AIH SetNotify, message3 stores connection type3. Correction: previous ledger fourth fgMPCAihConnect argument is media type, not CM tag; actual tag instance+384*i+0x40, group tag+0x10 matches disconnect wait. Command58 zero-payload stop-state handler calls fgMPC1UnsetMMedInf -> local disconnect0x44e148; publishes state128 only on success, but wait error may log/continue. Actual state table binding, driver exit/restart, HOME order pending. No gate closure, tests, code, CI, firmware/device changes.

## 2026-12-07 — MPC58 playback class and RM serialization

[Detailed evidence](worklog/2026-12-07-b2b-mpc58-playback-class-and-rm-serialization.md). Fresh accepted ZIP/4.bin/BIT17 extraction, three binaries match. Command58 jump table -> actual class dispatcher: class0 only nonnull stop-state handler, selector eMPC1MapPbMdToPbClass reads distinct playback fields, not instance state128/129. RM set serializes ioctl under record semaphore, RM close manages callback/refcount under bookkeeping semaphore; no explicit task join identified. Driver component53 descriptor and set callback relocation bound; kernel dispatch/actual full-stop class0 producer and exit/restart proof pending. B03 refined, no gates closed. No tests, CI, firmware/device changes or PCM.

## 2026-12-07 — AudioIn stop mode18 and playback class0

[Evidence](worklog/2026-12-07-b2b-audioin-stop-mode-and-playback-class0.md). Fresh accepted ZIP/BIT17 extraction, three binaries match. Actual AudioIn proxy/manager -> mrAudInStop(1) -> MPC52 mode18; ten class handlers resolve same stop body. Content14 stop calls AIH disable and publishes playback tuple(1,2,18), class0; message2 bound to base wrapper slot+0x20, distinct from instance/CM events. Wrapper wait exhaustion does not change send result; full-stop error may be logged and ignored upstream. Upper PBMG UOP binding, AIH mask16 producer, kernel RM and actual driver exit/HOME order pending. No gates, code, tests, CI, device or PCM changes.

## 2026-12-07 — PARTY disable event and PBMG stop binding

[Evidence](worklog/2026-12-07-b2b-party-disable-event-and-pbmg-stop-binding.md). Exact retained accepted binaries rehashed. UOP8 stop parameter/queue sync, command creator and AudioIn proxy+0x2c slot bound (actual queue consumer still pending). AIH disable selector7/message8 -> component53 resource0x102 type2 -> PARTY on/off endpoint; driver semaphore and buffer-control reset, not free/exit. Event25 normal disable success and event26 failure -> mask16/result1/2; event25 also possible invalid state, delivered before normal state4 store. Prior enable/disable call-site address corrected. B03 refined; kernel dispatch, actual driver exit/restart and HOME pending. No code/tests/CI/device/PCM changes. B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — PBMG command consumer and OSAI task exit

[Evidence](worklog/2026-12-07-b2b-pbmg-command-consumer-and-osai-task-exit.md). Exact retained accepted binaries rehashed; rm.ko/osai.ko newly extracted from asserted accepted BIT17. Normal outer queue -> mrPBSendUOP -> CPBEntry creator/processor -> command check/conditional execute -> AudioIn proxy bound, UOP result callback distinct. Component53 getter in actual driver registration table and RM registration bridge identified; request-pointer provenance pending. OSAI x_thread_exit removes own list entry, frees handle and calls complete_and_exit(NULL,0); no join export found in inspected module. Not driver-restart synchronization proof. B03 refined, all routes retained, no code/tests/CI/device/PCM changes. B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — RM registration and disconnect boundary

[Evidence](worklog/2026-12-07-b2b-rm-registration-set-and-disconnect-boundary.md). Five retained accepted binaries rehashed. RM early/late registration receiver and normal registered component53 set callback provenance mapped from driver table through record+0x10 and kernel resource dispatch. Late callback-agent transport not fully qualified. _AudInDisconnect only validates arguments; ordinary RM close is bookkeeping, not a driver task join. AIH supplies condition callback but inspected ordinary open outputs3/24 while callback install requires4; no inferred live installation. Upper restart serialization/HOME order pending. No code/tests/CI/device/PCM changes. B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — PBMG engine end and AMB HOME admission

[Evidence](worklog/2026-12-07-b2b-pbmg-engine-end-and-amb-home-admission.md). Fresh accepted extraction, six module hashes match. UOP56 synchronous direct PBMG dispatch -> CPBEntry::mrEnd -> actual AudioIn proxy full uninit; result signaled before command deletion; engine index reset only after zero result. HOME wrapper masks result, stop22 queued separately; AMB resume message2 explicitly uses no-wait branch. Neither certifies driver task exit. AMB consumer/PSESONY activation ordering and restart evidence pending. No code/tests/CI/firmware/device/PCM changes; all routes retained, B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — AMB resume callback and AEE FIFO order

[Evidence](worklog/2026-12-07-b2b-amb-resume-callback-and-aee-fifo-order.md). Fresh accepted extraction, six hashes match. AMB msg2 consumer -> native pause wait -> target resume callback -> WGL/active index and app notification; PSESONY registered resume wrapper/view show bound. Playback stop22 and pause use same per-handle FIFO under normal admission, so conditional stop-handler-before-pause ordering identified; failed enqueue, skipped state, ignored stop result and async driver exit remain distinct. a_am_get_active_app readback reference only. B01/B03 refined; all 16 routes retained. No tests/code/CI/device/PCM changes. B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-07 — Frank 13 close / Frank 14 resume readiness

[Migration receipt](worklog/2026-12-07-frank13-migration-checkpoint.md). Prior cursor preserved immutably; live cursor compacted. B2-A legitimate software-origin acquisition critical; B2-B extensive static chain and conditional HOME order mapped, independent resource retirement/restart and physical acceptance pending. All 16 routes retained, no gate closure; C blocked, 0261 reserved, corrected 0260 intact. No new technical source, tests, CI or device action. Resume [single cursor](CHAT_HANDOFF.md).

- 2026-12-09: [FunctionService XMB input focus consumer](worklog/2026-12-09-b2a-functionservice-xmb-input-focus-consumer.md) — static matching registration and AUDIO consumer; final indirect targets/admission unproved.

- 2026-12-09: [xMB focus interface slot binding](worklog/2026-12-09-b2a-xmb-focus-interface-slot-binding.md) — exact relocated slots and navigation broadcast boundary, consumer translation pending.

- 2026-12-09: [xMB navigation notification consumers](worklog/2026-12-09-b2a-xmb-navigation-notification-consumers.md) — bounded static navigation/play action distinction; A01/A02 critical path.

- 2026-12-09: [FunctionService registration/loader lifetime](worklog/2026-12-09-b2a-functionservice-registration-loader-lifetime.md) — exact entry and callback inventory, dependency unload boundary; legitimate requester pending.

- 2026-12-09: [Native name resolution/cached identity](worklog/2026-12-09-b2a-native-app-name-resolution-and-cached-identity.md) — actual own-name resolution, lookup precedence, cached-ID boundary; legitimate admission pending.

- 2026-12-09: [Native AppManager load and registration boundary](worklog/2026-12-09-b2a-native-appmanager-load-and-registration-boundary.md) — actual descriptor-driven load, async consumer, object registration distinction.

- 2026-12-09: [Native pending queue and lifecycle callbacks](worklog/2026-12-09-b2a-native-pending-queue-and-app-lifecycle-callbacks.md) — exact xFw consumer and native index1 lifecycle binding; internal InitDone ordering pending.

- 2026-12-09: [Native loader InitDone and callback admission](worklog/2026-12-09-b2a-native-loader-initdone-and-callback-admission.md) — exact normal loader order and descriptor check in six native registrars.

- 2026-12-09: [Descriptor profiles and Settings registration correction](worklog/2026-12-09-b2a-descriptor-profile-and-settings-registration-correction.md) — exact profile counts, actual branch selection at all29 bounded callsites.

- 2026-12-09: [External REL registration producer screen](worklog/2026-12-09-b2a-external-rel-registration-producer-screen.md) — bounded scan coverage, syntactic candidate limitations and xMRA observer interface collision.

- 2026-12-09: [Integration comparison and native command-reply boundary](worklog/2026-12-09-b2a-integration-design-and-command-reply-boundary.md) — exact terminal reply/menu-factor/failure HOME boundaries; provisional origin-aware design preference.

- 2026-12-10: [Native REL ABI fixture and AudioIn task observation](worklog/2026-12-10-b2-native-rel-abi-fixture-and-audioin-task-observation.md) — original build-only test2/2 PASS; kernel task name and entry provenance, passive observation candidate.

- 2026-12-10: [B03 task evidence oracle and legacy loader identity](worklog/2026-12-10-b2b-task-retirement-oracle-and-legacy-loader-identity.md) — exact static legacy runtime identities, build fixture regression2/2, host task oracle7/7.

- 2026-12-10: [B03 passive proc capture and controlled host lifecycle](worklog/2026-12-10-b2b-passive-proc-capture-host-lifecycle.md) — 16 unit tests, real local child lifecycle, separate visibility and source context; A01 local runtime blocker.

- 2026-12-10: [Native disc/startup origin boundaries](worklog/2026-12-10-b2a-native-disc-and-startup-origin-boundaries.md) — actual contextual non-FUNCTION producers and shared terminal reply; LoadAsync return correction.

- 2026-12-10: [Extension source feasibility and native restart boundary](worklog/2026-12-10-b2a-extension-source-feasibility-and-native-restart-boundary.md) — bounded source inventory, actual One Touch Play force restart and SYSCON reconciliation binding.

- 2026-12-10: [PRML application inventory and RelSample reference](worklog/2026-12-10-b2a-prml-application-inventory-and-relsample-reference.md) — bounded source/API search, packaged declarations versus static identity, concrete sample lifecycle.

- 2026-12-10: [Packman PRML resolution and descriptor mapping](worklog/2026-12-10-b2a-packman-prml-resolution-and-descriptor-mapping.md) — native filesystem resolver and bounded static descriptor/path/name comparison.

- 2026-12-11: [Shared Settings identity and lifecycle dispatch boundary](worklog/2026-12-11-b2a-shared-settings-identity-and-lifecycle-dispatch-boundary.md) — shared static path and callback-return masking; bounded B03 observation preparation.

- 2026-12-11: [B03 passive observation preflight and exact target tools](worklog/2026-12-11-b2b-passive-observation-preflight-and-target-tools.md) — packaged tool identity and [P0/P1 plan](airplay/B03_PASSIVE_OBSERVATION_PLAN.md), no target execution.

- 2026-12-11: [Dual native acquisition qualification and B03 exit guard](worklog/2026-12-11-dual-native-acquisition-qualification-and-b03-exit-guard.md) — operator D-030 update, common qualification criteria, historical chronology, revised P1 readiness.

- 2026-12-11: [0261 acceptance and post-release extensibility](worklog/2026-12-11-0261-operator-acceptance-and-post-release-extensibility.md) — D-031/032/033 and [future architecture](architecture/POST_0261_EXTENSIBILITY.md).

- 2026-12-11: [B03 normalized capture ingest host tests](worklog/2026-12-11-b03-normalized-capture-ingest-host-tests.md) — exact oracle and new host-only ingest 15/15 PASS.

- 2026-12-11: [Native X2 script interface boundary](worklog/2026-12-11-b2a-native-script-interface-boundary.md) — existing script declarations/list versus execution and acquisition, bounded negative evidence.

- 2026-12-11: [Declarative native service-load boundary](worklog/2026-12-11-b2a-declarative-service-load-boundary.md) — actual main PRML module declarations and native loader path, hosting not admission.

- 2026-12-11: [Service/application dependency comparison](worklog/2026-12-11-b2a-service-app-base-dependency-comparison.md) — common native base, inherited dependencies and readiness boundary.

- 2026-12-11: [A03 parameter buffer and activation boundary](worklog/2026-12-11-b2a-dlna-parameter-buffer-and-activation-boundary.md) — correct earlier flag interpretation, distinguish wrapper lifecycle from target completion.

- 2026-12-11: [Frank 14 close / Frank 15 resume readiness](worklog/2026-12-11-frank14-close-frank15-resume.md) — remote verification, immutable cursor and exact pending dependency, no new qualification.

- 2026-12-11: [Frank 15 REL runtime probe and B03 batch guard](worklog/2026-12-11-frank15-rel-runtime-probe-and-b03-batch-guard.md) — original host dynamic-load analogue and independently reviewed capture interval/provenance guard, combined 27/27 PASS; no ARM/Sony runtime or physical qualification.

- 2026-12-11: [Independent ARMv6 dynamic REL laboratory candidate](worklog/2026-12-11-frank15-armv6-dynamic-rel-lab.md) — original PID1 syntax PASS; exact isolated CI 48803386150 pending runtime result, not Sony qualification.

- 2026-12-11: [Local native baseline recovery and actual loader binding](worklog/2026-12-11-frank15-local-native-baseline-and-loader-binding.md) — exact accepted image recovery and bounded 8/8 static glibc binding checks, not runtime or admission qualification.

- 2026-12-11: [A02 static-policy consumers and dynamic identity](worklog/2026-12-11-frank15-a02-static-policy-consumer-boundary.md) — native lookup/registration and previous-versus-target null-handling refinement, six static checks PASS.

- 2026-12-14: [B03 framed raw evidence normalization](worklog/2026-12-14-frank15-b03-framed-raw-normalization.md) — eight new and fifteen prior host tests PASS; deterministic exact correspondence, no target adapter or physical proof.

- 2026-12-14: [B03 integrated correspondence and local adapter](worklog/2026-12-14-frank15-b03-integrated-correspondence-local-adapter.md) — 36/36 local tests PASS; actual local two-pass sample and child directory lifetime, no Sony collection or admission proof.

- 2026-12-14: [A01 native control-policy provenance](worklog/2026-12-14-frank15-a01-native-control-policy-provenance.md) — 12/12 static assertions; availability getter and writer linked through native XIF; no source admission proof.

- 2026-12-14: [Supported extension materials and shipped network contracts](worklog/2026-12-14-frank15-supported-extension-and-network-contract-screen.md) — official model-specific source catalog, bounded native XML/action and binary literal screen, explicit implementation blocker matrix; no new route or runtime proof.

- 2026-12-14: [FunctionService external lifetime boundary](worklog/2026-12-14-frank15-functionservice-external-lifetime-boundary.md) — five static destructor/cleanup sites and bounded 537-ELF provider screen, no runtime or admission proof.

- 2026-12-14: [Constructive implementation and direct ABI matrix](worklog/2026-12-14-frank15-constructive-implementation-direct-abi-matrix.md) — 49/50 strong imports matched statically in seven candidates, explicit host dependency and remaining destructor gap; architecture feasibility only.

- 2026-12-15: [Origin-aware service extension boundary](worklog/2026-12-15-frank15-origin-aware-service-extension-boundary.md) — eight direct branch groups/29 sites and 12 exact word assertions, proposed minimum design contract and explicit architecture blocker.

- 2026-12-15: [Native special-data audio configuration boundary](worklog/2026-12-15-frank15-native-special-data-audio-config-boundary.md) — 14 static assertions PASS, actual downstream configuration binding; no acquisition or runtime proof.

- 2026-12-15: [Native Gracenote device-origin startup](worklog/2026-12-15-frank15-native-gracenote-device-startup-origin.md) — actual conditional software startup, target61 vs target14 descriptor comparison, 20 static assertions PASS; no AUDIO admission.

- 2026-12-15: [XMB-close source reconciliation](worklog/2026-12-15-frank15-xmb-close-source-reconciliation.md) — actual upstream producer and matching XIF dispatch, 15/15 static checks; 21 bounded host producer sites, no new admission proof.

- 2026-12-15: [Host app-change producer classification](worklog/2026-12-15-frank15-host-app-change-producer-classification.md) — 21/21 direct sites, eight groups, 30 dispatch entries, eight instruction checks; no new admission proof.

- 2026-12-15: [Native factor-command ingress](worklog/2026-12-15-frank15-native-factor-command-ingress.md) — exact accepted image, conditional driver ordering, callback and XIF provenance; 25 static assertions PASS, no new acquisition proof.

- 2026-12-15: [Native callback registration provenance](worklog/2026-12-15-frank15-native-callback-registration-provenance.md) — actual registration/receive identity, hardware buffer, callback transport and return masking; 30 static assertions PASS, no new acquisition proof.

- 2026-12-15: [CEC configuration versus source trigger](worklog/2026-12-15-frank15-cec-configuration-versus-source-trigger.md) — five bounded host CEC callback sites, settings consumer and 40 static assertions PASS; actual TV source trigger unresolved.

- 2026-12-15: [BT versus AUDIO native playback comparison](worklog/2026-12-15-frank15-bt-audio-native-playback-comparison.md) — exact modules, 28/28 static checks; distinct playback preparation, independent source admission remains unresolved.

- 2026-12-16: [BT connection context and IFCON mode](worklog/2026-12-16-frank15-bt-connection-context-and-ifcon-mode.md) — 38 static assertions PASS; actual callback and existing-media gate, distinct mode notification, no automatic acquisition proof.

- 2026-12-16: [NFC pairing versus source admission](worklog/2026-12-16-frank15-nfc-pairing-versus-source-admission.md) — 27 static assertions PASS; actual pairing consumer, separate power-on labels, upstream origin unresolved.


- 2026-12-16: [Original NFC producer](worklog/2026-12-16-frank15-nfc-original-producer.md) — actual IFCON callback, host payload and pairing consumer bound; distinct native admission ingress and model3 receive order; 71/71 static assertions PASS, no runtime or independent acquisition proof.

- 2026-12-16: [Native notification predicates and HDMI status boundary](worklog/2026-12-16-frank15-native-notification-predicates-hdmi.md) — 104/104 static assertions, 16/16 abstract independent comparisons PASS; scoped HDMI consumer bypass, no source admission or runtime proof.

- 2026-12-16: [Native resume tag producer audit](worklog/2026-12-16-frank15-native-resume-tag-producer-audit.md) — 84/84 static assertions PASS, all10 parameterized producers and six source-adjacent plain-resume destinations resolved; contextual tag, not source acquisition proof.

- 2026-12-22: [Accepted inputs restored; A01 passive source-trigger plan](worklog/2026-12-22-frank15-accepted-inputs-restoration-and-passive-source-observation-plan.md) — accepted 0260 members/4.bin/rootfs/bdpprog and four X2 modules rehashed on a reset host; anchor partition re-derived (9/4/54 of 67), no new origin; plan [A01_PASSIVE_SOURCE_TRIGGER_PLAN](../airplay/A01_PASSIVE_SOURCE_TRIGGER_PLAN.md) NOT AUTHORIZED.

- 2026-12-22: [Transition request funnel, plSMgrSTAR service, PartyStartStop module](worklog/2026-12-22-frank15-transition-request-funnel-and-party-startstop-module.md) — single-funnel structure in libX2, no attested client for the plSMgrSTAR XIF service (0/170 `.rel`), 87/170 `.rel` use RequestStartUpApp via XAppBase, and the previously unreversed native PARTY start/stop module (app 72, CPartyMWIF). Bounded static scan; no route or gate change.

- 2026-12-22: [xParty service does not touch the source transaction](worklog/2026-12-22-frank15-xparty-service-does-not-touch-source-transaction.md) — 12 direct edges from Party-named functions, all power/standby/mute, resume and XMB menu callbacks; none into the function/transition entry. PartyStartStop(app72)+CPartyMWIF+xParty closed as an A01 acquisition candidate.

- 2026-12-22: [Transition controller vtable slot resolution](worklog/2026-12-22-frank15-transition-controller-vtable-slot-resolution.md) — `_ZTV24CAppTransitionController` slots resolved from `.rel.dyn` (StartNewRequest +0x3c, CheckPermission +0x40, InactivateApplication +0x44); no second entry into the funnel. No route or gate change.

- 2026-12-22: [`--requestor` producer inventory](worklog/2026-12-22-frank15-requestor-option-producer-inventory.md) — 9 files carry the requestor literal in the accepted rootfs; the category is a formatted option, not an identity. No new admission surface.

- 2026-12-22: [Native AUDIO request producer chain closed](worklog/2026-12-22-frank15-native-audio-request-producer-chain-closed.md) — constant requestor 4 and target 14 in `ReqStartDefaultApp` (0x5f10), sole caller `UpdateMainState+0x134`; full chain from IFCON command to ExecuteFunctionChangeRequest evidenced. No route or gate change.

- 2026-12-22: [Pending target writers fully enumerated](worklog/2026-12-22-frank15-pending-target-writers-complete-enumeration.md) — seven writers of this+0x14/+0x18/+0x1c, only DetectFunctionCommandWithFactor externally driven; no hidden software-origin writer.

- 2026-12-22: [Operator clarification — manual source selection native; session-end rule](worklog/2026-12-22-frank15-operator-clarification-manual-source-selection-and-session-end.md) — automatic AUDIO acquisition withdrawn (D-013 superseded), B2-A closed by policy, session-end matrix confirmed; remaining: B2-B, Gate C, integration, 0261.

- 2026-12-22: [B2-B native teardown helper map](worklog/2026-12-22-frank15-b2b-native-teardown-common-helper-map.md) — `pb_send_msg_and_resume_home` ~50 callers incl. AUDIO notify-default and `pb_party_stop`; CLI path never calls it. Open: whether media 29 reaches a call site.

- 2026-12-22: [B2-B party-stop message id decoded](worklog/2026-12-22-frank15-b2b-native-teardown-common-helper-map.md) — jump table 0x58c194: index 16 -> pb_party_stop (HOME), 22 -> pb_party_stop_internal (limbo), 15 -> singer_start; CLI sender uses 0x16. Emitter of 16 open.

- 2026-12-22: [B2-B message 16 emitter found](worklog/2026-12-22-frank15-b2b-message16-emitter-found-xparty-service.md) — `pbk_party_stop` 0x5831b4 sends message 16; callers: `pb_osc_item_stop_select` and `CParty::pbk_party_stop` (xParty XIF service). Native stop+HOME reachable via served XIF method.

- 2026-12-22: [B2-B teardown map (working reference)](../airplay/B2B_TEARDOWN_MAP.md) — consolidated: message 16 → pb_party_stop → pb_send_msg_and_resume_home; emitters; xParty FuncID 0x76; limbo path (message 22); open questions.

- 2026-12-22: [AirPlay backend contract](../airplay/BACKEND_CONTRACT.md) — backend binary contract derived from recorded decisions (CLI channel, native teardown, session rules, PCM contract, gates); one OPEN item on the teardown transit.

- 2026-12-22: [Backend session flow and teardown transit](airplay/BACKEND_FLOW.md) — state machine + CLI mapping per transition; transit options A/B/C and the diagnostic `audio_in test quit` finding.

- 2026-12-22: [D-034 — 0261 adds the product CLI command for the native state-0 stop](../airplay/DECISIONS.md) — option B accepted: `party_stop_native` -> `pbk_party_stop(0)` -> message 16 -> `pb_send_msg_and_resume_home`.

- 2026-12-22: backend skeleton in C (`backend/`) — session state machine + CLI mapping + Gate C guard; host self-test PASS; ARMv6 static build sha 98d454f5…
