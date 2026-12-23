# AirPlay decisions and supersessions

This file records decisions that should survive chat/session boundaries.

## D-001 — GitHub is canonical

**Status:** ACCEPTED

`Allukardh/FrankenSony-Build-Lab` on `main` is the live source of truth. Google Drive is the delivery/exchange channel for large artifacts and also the preserved raw historical archive; it is not the live engineering authority. Chats and Cherry/DeepSeek material remain historical evidence unless reviewed and promoted here.

## D-002 — Classic transport baseline is TEST5

**Status:** ACCEPTED / FROZEN

Shairport Sync 5.5.1 Classic with the mbedTLS `/dev/urandom` correction is the accepted protocol baseline. Do not reopen mDNS QU, PIN/TLS or Apple-Challenge investigation without new contradictory evidence.

**Audit qualification 2026-12-03:** frozen historical session/transport evidence only; not a release approval for PCM integrity, timing, all network cases, old stdout backend or old config. Exact TEST5 config permitted session interruption, contrary to later D-016 policy, and disabled statistics. Do not reuse unchanged for product. See [correctness audit](../worklog/2026-12-03-audit-omni-and-airplay-signal-integrity.md).

## D-003 — AirPlay 2 waits

**Status:** ACCEPTED

Do not use AirPlay 2 to mask a local audio-pipeline problem. Close Classic with correct native Sony audio behavior first; then enable/test AirPlay 2.

## D-004 — EffectSound/AudMix is laboratory-only

**Status:** SUPERSEDED FOR PRODUCT

The route is technically valuable and physically proved to carry PCM, but TEST6.1 did not match native Sony SOUND EFFECT/SOUND MODE behavior or quality. Keep probes/evidence; do not continue product development on this endpoint.

## D-005 — native 44.1 kHz is real

**Status:** ACCEPTED

`SE_DEFAULT_FS` runtime evidence proves native 44.1 kHz support. The statement “the Frank is internally fixed at 48 kHz” is superseded.

## D-006 — product ingress must converge before Sony global processing

**Status:** ACCEPTED

The final backend must behave like a real source before the SOUND EFFECT-controlled processing chain. Producing audible stereo after that decision point is insufficient.

## D-007 — PARTY is the current native ingress architecture

**Status:** ACCEPTED AS CURRENT ARCHITECTURE; native lifecycle/UI physical validation passed, PCM validation pending

Static reverse proves `PB_MEDIA_AUDIO_PARTY=29` reaches common AudioIn playback, is described as LPCM/stereo/16-bit and skips physical input selection while retaining normal playback ownership. Physical Gate B1 testing proved the native PARTY listener lifecycle and Sony PARTY presentation on the real Frank without PCM.

If runtime PARTY PCM ownership later fails for a new, well-instrumented reason, revisit the decision from evidence; do not automatically fall back to EffectSound.

## D-008 — use Sony host/runtime ownership

**Status:** ACCEPTED

Standalone Frank code must operate as a client of the already-running Sony playback owner rather than creating a second MPC owner. The exact production boundary may use the safest native Sony mechanism proved by the active gates.

## D-009 — AirPlay source is AUDIO(9), never automatic TV/source switching

**Status:** SUPERSEDED by D-013

Historical rule: AirPlay output was permitted only while the user manually selected AUDIO and the backend was forbidden from changing source automatically.

This manual-only policy is no longer the product requirement.

## D-010 — physical tests are gated

**Status:** ACCEPTED

Order is intentionally discriminant-driven. PARTY lifecycle, source-control switching and first PCM must remain separate physical gates until independently closed.

Do not merge these into a convenience test.

## D-011 — old DeepSeek/Cherry implementations are legacy, current baselines are canonical

**Status:** ACCEPTED

Historical DeepSeek/Cherry implementations remain legacy and are not trusted merely because they once worked. The current ChatGPT-led M16.R.0259 and accepted corrected M16.R.0260 baselines are canonical because they were independently rebuilt, audited and physically accepted in the current process.

## D-012 — documentation is part of gate completion

**Status:** ACCEPTED

Every meaningful validation or refutation must update `docs/CANONICAL_STATE.md` and the relevant detailed evidence before moving to the next gate. This is what makes new-chat continuation possible without importing old transcripts.

## D-013 — AirPlay activation automatically selects AUDIO(9)

**Status:** ACCEPTED PRODUCT REQUIREMENT

When a real AirPlay playback/session becomes active, Frank should automatically select the dedicated AirPlay function:

```text
AirPlay activation
 -> request Sony AUDIO function
 -> require FunctionStatus = 9
 -> enable/start PARTY audio path
```

This deliberately mimics the comfortable behavior of a native AirPlay television: the user should not have to select AUDIO manually before using AirPlay.

The automatic transition must use a Sony-native source-control path rather than a synthetic UI/key hack when possible.

Gate discipline remains:

1. Gate B1: PARTY lifecycle/source stability, zero PCM, initially with AUDIO selected manually to isolate PARTY behavior.
2. Gate B2: native automatic source-control transition to AUDIO(9) and disconnect return to HOME, zero PCM.
3. Gate C: first controlled PARTY PCM using the accepted lifecycle and source-control behavior.
4. Then production Shairport integration.

## D-014 — normal AirPlay disconnect returns Frank to HOME

**Status:** ACCEPTED PRODUCT REQUIREMENT / NATIVE HOME ARCHITECTURE STATICALLY RESOLVED

The previous proposal to remember and restore the function that was active before AirPlay is superseded.

Accepted normal behavior:

```text
AirPlay session owns AUDIO
 -> AirPlay disconnect/end
 -> native PARTY cleanup
 -> return Frank to HOME/PSESONY
```

Manual user control remains authoritative. If the user deliberately leaves AUDIO while the AirPlay session is still alive, the backend must not repeatedly force AUDIO, and a later background-session disconnect must not tear the user away from that manually selected function merely to go HOME.

Static reverse has now resolved the Sony-native PARTY HOME path:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

This path is the accepted product teardown architecture. Physical B2-B validation remains pending. No synthetic remote-key path is accepted for production use.

## D-015 — receiver behavior must be frozen before M16.R.0261 is product-complete

**Status:** ACCEPTED PROCESS REQUIREMENT

The project must not wait until the final AirPlay firmware is installed to decide routine receiver behavior such as pause handling, manual source override, reconnect, volume or standby policy.

Before M16.R.0261 can be declared product-complete, the receiver-policy matrix in:

```text
docs/worklog/2026-09-14-airplay-product-behavior-research.md
```

must be reviewed, implemented where in scope and physically validated where behavior is externally visible.

Already accepted invariants remain:

```text
real playback activation -> AUDIO(9)
normal end while AirPlay owns AUDIO -> HOME
manual source choice -> user wins
Sony SOUND EFFECT remains authoritative
```

## D-016 — AirPlay receiver behavior matrix is accepted

**Status:** ACCEPTED PRODUCT REQUIREMENT

The operator reviewed and accepted the behavior direction documented in `docs/worklog/2026-09-14-airplay-product-behavior-research.md`.

The accepted product semantics include:

```text
mere discovery/pre-connect      -> do not steal source
real playback activation        -> AUDIO(9)
Frank already on AUDIO          -> no redundant switch
pause                           -> stay on AUDIO; session remains owned
seek/flush/track change/gap     -> stay on AUDIO; no HOME bounce
clean disconnect                -> HOME if AirPlay still owns AUDIO
manual source/HOME selection    -> user wins; stop/flush PARTY and end/drop AirPlay when practical
new sender / fast reconnect     -> avoid HOME flash between immediately replacing sessions
network/sender death            -> cleanup; HOME only if AirPlay still owns AUDIO
AirPlay volume/mute             -> integrate with Sony master volume/mute rather than double-gain when practical
Sony SOUND EFFECT               -> never changed by AirPlay
metadata/transport hooks        -> preserve in backend architecture
Classic active sender policy    -> conservative single-active-session baseline
```

Only a session that still owns AUDIO may send Frank HOME when it ends.

## D-017 — active AirPlay playback must defeat Frank Auto Standby; wake-on-AirPlay is not required

**Status:** SUPERSEDED IN IMPLEMENTATION DETAIL by D-020

The product requirement remains that genuine AirPlay playback must not be interrupted by Frank Auto Standby, and wake-on-AirPlay is not required.

Earlier wording kept open the possibility of explicit FrankenSony timer management. Fresh PARTY-specific reverse now proves that Sony PARTY lifecycle itself participates in the native Auto Standby/power policy. Therefore no custom keepalive/timer workaround is to be designed unless contradictory physical evidence appears.

## D-018 — reuse Sony native PARTY UI before considering a custom AirPlay screen

**Status:** STRENGTHENED / SUPERSEDED by D-019

Earlier reverse proved individual PARTY metadata widgets. Fresh display-dispatch reverse proved the stronger statement that `PB_MEDIA_AUDIO_PARTY=29` has an explicit normal Sony playback-screen path, and Gate B1 later physically confirmed that presentation on Frank.

## D-019 — PB_MEDIA_AUDIO_PARTY=29 native Sony UI is the accepted primary AirPlay presentation architecture

**Status:** ACCEPTED / STATIC + PHYSICAL PASS

Static reverse proves both Sony normal-display entry points contain explicit media-type-29 branches:

```text
pb_normal_display()
pb_normal_first_display()
```

The PARTY branch performs:

```text
pb_normal_basebar_display(...)
pb_normal_show_party_mode_id()
pb_normal_show_party_wgt(1)
pb_party_mode()
```

Native PARTY metadata/state paths drive real Sony WGL widgets for:

```text
title
artist
album
device/singer name
channel/bitrate context
playback state/icon
current time
total time
progress/timebar
```

Physical Gate B1 testing confirmed that listener start on real Frank changes the plain AUDIO screen to Sony PARTY presentation before any PCM, and internal PARTY stop removes those elements cleanly.

Observed presentation included:

```text
upper-left:  musical-note icon + PARTY Host
upper-right: musical-note icon + Main + S24.6Mbps
```

Shairport Sync 5.5.1 exposes matching metadata/session information (`minm`, `asar`, `asal`, `astm`, `caps`, `prgr`, `pbeg`, `pend`, `pfls`, `prsm`, `pvol`, `snam`), so the production adapter can map AirPlay state into the native Sony PARTY presentation rather than owning a parallel UI.

Accepted UI hierarchy:

```text
1. Sony native PARTY playback UI
2. expose/reuse additional native PARTY widgets if physical presentation needs adjustment
3. custom FrankenSony AirPlay screen only if native PARTY UI is later physically disproved as usable
```

Album artwork is explicitly **not yet proved** on the PARTY UI. Shairport can provide cover art, but no native PARTY artwork setter has been established; artwork is optional/deferred and must not force a custom player architecture.

Primary proofs:

```text
docs/worklog/2026-09-14-party-native-ui-product-capability-proof.md
docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md
```

## D-020 — Auto Standby is closed as a native Sony PARTY lifecycle concern

**Status:** ACCEPTED / ARCHITECTURALLY CLOSED

Fresh static reverse proves PARTY lifecycle directly participates in Sony power/Auto-Standby policy:

```text
pb_party_init()
 -> d_md_get_auto_power_off_type()
 -> a_cfg_get_bdv_auto_standby()
 -> d_ifcon_set_bdv_host_status()

pb_party_uninit()
 -> d_ifcon_set_playing_music(0)
 -> a_cfg_get_bdv_auto_standby()
 -> d_md_get_auto_power_off_type()
 -> d_ifcon_set_bdv_host_status()
```

Therefore FrankenSony must **not** add periodic fake keys, a custom keepalive or an independent Auto-Standby timer hack for AirPlay.

Normal long-run product testing may still confirm that continuous PARTY/AirPlay playback remains powered beyond the operator's 30-minute interval, but this is validation of Sony's native behavior rather than an open architecture task.

Reopen Auto Standby engineering only if contradictory physical evidence appears.

## D-021 — CLI `party_stop` is internal PARTY stop, not product-level HOME teardown

**Status:** ACCEPTED / PHYSICALLY AND STATICALLY SUPPORTED

Gate B1 remains accepted for the internal PARTY lifecycle, but later reverse proved that the CLI stop path ends with:

```text
a_amb_pause_app("playback")
```

and does not resume `PSESONY`.

Physical behavior after laboratory B1 testing included HOME being unavailable and `NOT.USE` appearing while FUNCTION input cycling still responded. This is consistent with PARTY already being internally IDLE while application/playback ownership had not completed a HOME handoff.

Therefore:

```text
party_stop as B1 internal lifecycle primitive     ACCEPTED
party_stop as product disconnect/teardown         REJECTED
```

The product must use the native PARTY cleanup + `PSESONY` HOME path described in D-014.

## D-022 — incomplete source-switch primitives are closed; Gate B2-A now requires the full IFCON transaction

**Status:** ACCEPTED PROCESS/ARCHITECTURE DECISION

Two physically tested primitives are now closed as standalone real source-switch mechanisms:

```text
func_switch 9
 -> d_ifcon_set_target_function(9)
 -> TV remained TV
 -> FUNCTION_OF_SYSCON remained 0x04

func_sw20_input_switch 5
 -> AUDIO playback/UI presentation appeared
 -> front-panel remained TV
 -> FUNCTION_OF_SYSCON remained 0x04
```

The SW20 path is useful evidence that playback/UI ownership and the real SYSCON function are distinct layers, but it is not a complete source switch.

Gate B2-A must now reverse the normal Sony FUNCTION transaction before another physical source-switch probe:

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

Relevant static surface includes:

```text
pb_funcSwitch_init
pb_funcSwitch_cmd_ifcon_cb
pb_funcSwitch_type_ifcon_cb
pb_func_trans_refresh_proc
info_function_of_syscon_set
info_function_of_syscon_with_factor_set
info_function_cmd_reply_set

a_psesony_function_switch_cb
a_psesony_function_ifcon_changed_cb
a_psesony_function_cmd_changed_cb

d_ifcon_get_function_cmd_directly
d_ifcon_reply_function_cmd
d_ifcon_set_function_syscon
```

Do not promote `d_ifcon_set_function_syscon()` merely because it can set the effective state; first prove its legitimate position/order in the normal Sony transaction.

No new B2-A physical command should be issued until a new discriminant is derived from that reverse.

A future real source-switch PASS requires simultaneous agreement:

```text
screen/UI              AUDIO
front-panel/VFD        AUDIO
FUNCTION_OF_SYSCON     0x09
normal HOME/FUNCTION controls preserved
```

Exact continuation checkpoint:

```text
docs/worklog/2026-09-15-chat-handoff-gateB2-ifcon-function-command.md
```

## D-023 — `FRANK_CONTINUITY_LOG.md` is a permanent incremental project record

**Status:** ACCEPTED PROCESS REQUIREMENT

`docs/FRANK_CONTINUITY_LOG.md` is the single permanent engineering continuity history for the Frank project. It exists to preserve **how the project reached the current state** across chat/session limits without replacing canonical evidence.

Authority remains separated deliberately:

```text
CANONICAL_STATE   -> exact current truth
WORKLOG           -> detailed proof/evidence
DECISIONS         -> durable accepted/superseded decisions
HANDOFF           -> exact active-chat stop point
CONTINUITY_LOG    -> chronological engineering context: what worked, what failed, why decisions changed and what discriminant came next
```

For each meaningful physical result, static-reverse finding, route closure/supersession, architecture change, gate change or change of next discriminant:

```text
1. update/create detailed worklog/evidence;
2. update CANONICAL_STATE if current truth changed;
3. update FRANK_CONTINUITY_LOG;
4. update DECISIONS if a durable decision changed;
5. update the active handoff when the continuation checkpoint changed;
6. align README / ROADMAP / EVIDENCE_INDEX when navigation/status changed.
```

Continuity entries must separate, where applicable:

```text
OBSERVED
STATIC REVERSE / PROOF
INTERPRETATION
DECISION
NEXT DISCRIMINANT
```

An interpretation must never be silently promoted to observed/static fact.

New-chat reading order is:

```text
README.md
 -> docs/CANONICAL_STATE.md
 -> docs/FRANK_CONTINUITY_LOG.md
 -> current chat handoff
 -> detailed worklogs only as needed
```

The continuity log is **one file for the lifetime of the project**, updated incrementally; do not create per-chat continuity copies.


## D-024 — portable continuity and standing offline autonomy

**Status:** ACCEPTED PROCESS REQUIREMENT (operator request 2026-12-03).

Adopt [START_HERE](../../START_HERE.md), [working agreement](../WORKING_AGREEMENT.md), [continuity standard](../PROJECT_CONTINUITY_STANDARD.md) and one replaceable [live cursor](../CHAT_HANDOFF.md). D-023 historical evidence preservation remains binding; its old mandatory full-history reading order is superseded by selective relevant evidence after cursor reconciliation. PREPARED/IN PROGRESS/STABLE exact reachable checkpoints; no dependence on chat exports; meaningful decisions recorded promptly. Broad offline autonomy, generalization not accumulation, no new physical authorization and no changed product gates. Historical handoffs remain immutable references, not alternate live instructions.

## D-025 — Reversa Frank 09 reconciliation and policy precision

**Status:** ACCEPTED clarification of D-013/014/015/016/019/020 (historical operator decisions, reviewed 2026-12-03; no physical gate change).

Do not equate Shairport audio-active timeout/active_end with real session end; only valid current ownership permits HOME. No fixed master-volume reset at AirPlay entry/exit or unnecessary double attenuation. Classic second sender cannot displace active sender merely by connecting; accepted replacement after true end should avoid HOME flash. Native idle/power behavior remains Sony's responsibility; no wake requirement or custom timer. Preserve metadata/transport hooks and test field rendering, remote mapping and bidirectional volume when in scope; do not confuse capability with acceptance. Ensure manual-override/ownership checks are explicitly retained in B2/source-policy validation before PCM as feasible and final integration acceptance; old B3 label is historical, B4 wake superseded. Future Spotify/DLNA ideas are out of current scope. See [source review](../worklog/2026-12-03-reversa-frank-09-reconciliation.md).

## D-026 — Sony master volume is authoritative; upstream upgrade requires separate qualification

**Status:** ACCEPTED REQUIREMENT (operator reaffirmation of D-016); 5.6.3 preferred migration target, qualification pending.

Preserve existing Sony master volume/mute, remote/front-panel controls, SOUND EFFECT and normal source behavior. AirPlay volume requests should be mapped to the native master when supported, without a second independent gain stage, unexpected volume reset or feedback loop. Bidirectional sender feedback, safe initial volume reconciliation and mute behavior are acceptance debt, not implemented facts. Do not simply disable software volume without establishing safe native control. Keep the exact historical TEST5 baseline for comparisons. Evaluate the newer stable release separately for target compatibility, decoded PCM, session behavior and backend contract before replacing it. AirPlay 2 remains deferred. Audit hold unchanged. See [review](../worklog/2026-12-03-audit-shairport-563-and-master-volume.md).

### D-026 update — operator approval of 5.6.3 migration direction

Operator explicitly approves preference for newer stable Shairport releases, subject to target qualification before deployment. 5.6.3 is now the preferred migration target, not an accepted runtime. Preserve 5.5.1 as historical regression reference; do not silently promote old patches, deprecated dependencies or config. Prefer maintained decoder/discovery components where compatible; justify any exception. No change to Classic scope, native volume authority or engineering hold. See [migration review](../worklog/2026-12-03-audit-shairport-563-migration-qualification.md).

## D-027 — Classic session defaults and native standby reaffirmation

**Status:** ACCEPTED DIRECTION (operator delegated selection, 2026-12-03); exact runtime behavior pending qualification.

Preserve Shairport 5.6.3 defaults: `allow_session_interruption=no`, `session_timeout=60`, `active_state_timeout=10.0`. Enable statistics during qualification; product diagnostic verbosity subject to measured overhead. Confirm effective launch/config values. No new sender displaces a live principal merely by connecting; release a definitively ended session, respect manual HOME/source override, and use current-session identity for cleanup. Do not bind HOME to active_end or use network timeout for clean disconnect. Consider a short bounded reconnect grace only if justified by observed transition timing; no independent Sony standby timer, simulated keys or wake behavior. User reaffirmed Sony manages standby. See [consolidated audit](../worklog/2026-12-03-audit-consolidated-disposition-and-session-defaults.md). Engineering hold unchanged.

## D-028 — Retrospective audit closure and scoped release

**Status:** ACCEPTED by operator, 2026-12-03. Supersedes the audit hold in all historical records. Operator confirms the missing intermediate/TEST6.1 archives are no longer retained and accepts that they do not invalidate the project. Preserve evidence limitations; no repeat search/rebuild/flash solely for unavailable history. Offline corrective engineering and ordinary continuation authorized under D-024; hardware actions retain separate gates. Corrected 0260 is unchanged. D-026/027 remain binding. Prospective acceptance obligations in [closure ledger](../worklog/2026-12-03-audit-closure-and-corrective-acceptance.md) remain open until tested.

### D-026 qualification checkpoint — host PASS (2026-12-03)

Pinned 5.6.3 Classic host build, reference tests and version identity passed. This is not an accepted target receiver. Next isolate ARMv6 FFmpeg dependency build and file-only emulated decoder test; no automatic adoption of host OpenSSL, deprecated components or old patches. See [evidence](../worklog/2026-12-03-shairport-host-pass-armv6-decoder-qualification.md). D-028 release remains in effect.

### D-026 qualification checkpoint — ARMv6 decoder PASS (2026-12-03)

File-only FFmpeg ALAC decoding and unity conversion passed under ARM1136 QEMU; no target receiver acceptance. Compiler default Linux 5.10 target versus Frank 2.6.35 is a separate unresolved compatibility requirement. Do not deploy the diagnostic. See [evidence](../worklog/2026-12-03-ffmpeg-armv6-emulated-decode-pass.md).

### D-026 qualification checkpoint — isolated legacy guest PASS (2026-12-03)

Representative static ARMv5TE libc probe passed on real Debian 2.6.32 in system emulation with raw clock64 ENOSYS. Preserves the independent ARMv6 decoder PASS; does not certify their combined execution or the Sony kernel. No justification to modify libc for this observed fallback. See [evidence](../worklog/2026-12-03-legacy-guest-fallback-pass.md).

## D-029 — Prefer newest released component versions

**Status:** ACCEPTED by operator, 2026-12-03. Applies across FrankenSony, not just AirPlay. Always prefer the most up-to-date upstream released versions (including release candidates for qualification); check actual current releases and pin source identity before building. Never reject a newer version merely because Frank is old, because an older baseline already passes, or because a release is an RC. Investigate and attempt compatible integration first. Downgrade only on documented technical incompatibility or physical testing demonstrating inability to execute; preserve the exact evidence, attempted corrections and rationale. Keep previous successful builds as regression references, not automatic production choices. Security, functional acceptance, reproducibility and existing physical gates still apply; newest candidate is not automatically deployable. Recheck versions at integration milestones, not blindly track moving branches.

### D-029 qualification checkpoint — FFmpeg 9.1 PASS

9.1 supersedes 7.1.5 as preferred integration candidate after same byte-exact ARMv6 decoder test passed. No old-kernel or receiver acceptance implied. See [evidence](../worklog/2026-12-03-ffmpeg-91-pass-modern-core-prepared.md).

### D-029 qualification checkpoint — modern core PASS

libconfig 1.8.3 and Mbed TLS 4.3.0/TF-PSA-Crypto preferred after ARMv6 diagnostic pass; historical versions retained only as regression references. No full authentication, entropy readiness or receiver acceptance. See [evidence](../worklog/2026-12-03-modern-core-pass-dbus-qualification-prepared.md).

## D-030 — Preserve and compare native route alternatives

**Status:** ACCEPTED by operator, 2026-12-07. Maintain a [living native route registry](NATIVE_ROUTES.md) across B2-A/B2-B and subsequent native integration as appropriate. Preserve both viable alternatives and failed-scope evidence, with stable identity, status, rationale and next discriminator. Select the most suitable route based on actual evidence and native policy, not convenience or return code; selection does not discard alternatives. Supporting primitives and architecture references are not standalone complete routes. No automatic runtime fallback on ambiguous/partial transition, no reopening physically closed scopes without materially new evidence and justified test, no borrowed identities or permission bypass. Keep one native ownership path, user precedence, physical gates and D-023/024 continuity unchanged. A01 investigation priority with A02/A03 complementary is provisional engineering triage, not production acceptance.

### D-030 update — independent A01 and A02 qualification (2026-12-11)

**ACCEPTED by operator.** Continue investigating and, if feasible, independently qualify both A01 and A02, even if one qualifies first. A01 remains primary; A02 is a distinct engineering track, with possible future reuse motivation but no expanded protocol scope. Compare separate equivalent zero-PCM cases, select a single product ownership path by evidence. Do not deploy two competing managers or use automatic fallback. B2-A still requires a complete qualified path; dual-route investigation is an additional objective, not a silent two-PASS gate. Document blocked routes and actual dependencies. Separate physical authorization, known normal baseline and native exit required for each. B03 preparation in parallel; no repeat of isolated CLI stop that left abnormal controls. [Qualification/exit guard](../worklog/2026-12-11-dual-native-acquisition-qualification-and-b03-exit-guard.md).

### D-030 clarification — native path priority and constructive alternative threshold (2026-12-15)

**ACCEPTED by operator.** Operator clarification (2026-12-15): continue seeking and qualifying an existing native A01 admission path. Do not open the constructive alternative merely because the supported entry has not yet been found. The alternative may be opened only when evidence establishes that a suitable existing interface is absent, or when the credible ways of discovering it have been exhausted, or when a discovered path is shown to be technically unsuitable. Record the investigated hypotheses, negative evidence, remaining uncertainties and reason for the disposition; bounded negative searches alone do not establish absence. The 49/50 direct strong-import name/version matches are ABI evidence, not a percentage of implementation completion. Preserve A02 independently, all16 routes, original Sony arbitration, manual precedence and existing physical gates. No stock service modification is authorized by this clarification.

### D-030 research direction — source-trigger comparison (2026-12-15)

Operator observed automatic TV selection when powering LG OLED C2 (suspected HDMI-CEC), has not tested analog AUDIO, and welcomes pursuing differential native behavior to its conclusion. Do not assume factory automatic AUDIO trigger exists or require it for AirPlay. Compare authentic TV/CEC, BT/NFC where supported, and ordinary AUDIO paths; distinguish activation trigger, legitimate admission, shared transition and completion. If a capability is absent or infeasible, apply existing D-030 constructive threshold and design only what is missing, preserving native ownership and all gates. [Evidence and next discriminator](../worklog/2026-12-15-frank15-tv-audio-bt-trigger-transition-comparison.md). No new physical authorization or change to D-030 threshold.

## D-031 — M16.R.0261 is the AirPlay Classic acceptance milestone

**ACCEPTED by operator, 2026-12-11.** Finish fully functional 0261 under all existing B2/C, integrated native behavior and physical acceptance requirements. Operator's own ordinary home listening/use and explicit acceptance of the exact version/hash are required before advancing to post-0261 infrastructure. Technical PASS is necessary but not sufficient for this milestone. Capture real-use findings, correct and requalify issues as appropriate; no arbitrary test duration, automatic acceptance or early release. No new language/runtime or future protocol dependency added to 0261. D-030 dual-route qualification objective unchanged.

## D-032 — Post-0261 shared FrankenSony Core/API and selective extensibility

**ACCEPTED architecture direction, 2026-12-11; DEFERRED implementation.** After D-031 acceptance, improve shared infrastructure before the next protocol. Reuse qualified native source, session, teardown, PCM, metadata, Sony master volume/mute and observation interfaces through a single coherent versioned Core/API. Prefer cohesive C/C++ native core; keep Python laboratory tooling and existing shell; evaluate Lua first as lightweight scripting candidate, MicroPython only as justified, full Python optional, Rust/Zig cross-toolchain where needed. Qualify newest feasible releases under D-029, actual ABI/kernel/resource behavior, isolated reference guest, temporary authorized target execution and rollback before persistent integration. Do not install everything by default or add a script layer to the critical PCM path. No premature API expansion or additional dependency in 0261; reusable internal design only as useful to current work. AirPlay 2 remains next protocol preference, Spotify Connect and other justified mods later candidates, separate feasibility/acceptance. Exact API/IPC/version and runtime selections remain open. Operator welcomes proactive future suggestions under D-024. [Post-0261 architecture](../architecture/POST_0261_EXTENSIBILITY.md).

## D-033 — Deferred deeper kernel research, offline-first

**ACCEPTED future direction, 2026-12-11.** At a later/end-of-program stage, consider deeper kernel/driver reverse and diagnostics if offline research can spare the operator physical soldering or intrusive intervention. Not a prerequisite for 0261, Core/API, interpreters or next protocols. Preserve existing kernel UART success and closed proc-mem negative evidence; no automatic reopening, raw memory access or hardware operation. No promise of complete control. Any unavoidable physical procedure requires separate justification and explicit operator authorization. [Post-0261 architecture](../architecture/POST_0261_EXTENSIBILITY.md).

### D-013 update — operator clarification: manual source selection is the native behaviour (2026-12-22)

**ACCEPTED by operator.** On the Frank the only way to change output is the FUNCTION key on the remote; the only automatic selection is TV through HDMI-CEC (an external trigger). No native mechanism selects AUDIO automatically, so AirPlay does not select AUDIO: the user selects AUDIO manually before using AirPlay. `D-013` (automatic AUDIO acquisition) is **superseded** as a product requirement. The static investigation corroborates the absence (single transition funnel, IFCON as the only externally driven writer of the pending target, host HDMI status forwarder dead under the model-H predicate). Gate B2-A is **closed by policy, not by test**; all 16 routes under D-030 remain as historical evidence and no acquisition route is required by the product. The constructive alternative is moot: no source change is to be made. Keeping the Frank originality is the binding constraint.

### D-016 update — session-end matrix confirmed (2026-12-22)

**ACCEPTED by operator.** Clean TEARDOWN -> native PARTY cleanup + HOME (PSESONY) immediately. Pause -> session stays alive on AUDIO, no HOME; `active_state_timeout` (10 s) never triggers HOME (D-025). Abrupt loss (network/power) -> the session expires by Shairport `session_timeout` (60 s); only then cleanup + HOME. Manual source/HOME during a session -> user wins, no late HOME. Reconnect inside the 60 s window -> the new session takes over the AUDIO already active, no HOME. After a HOME caused by a real session end the next AirPlay use needs a manual FUNCTION -> AUDIO selection (native). Defaults 60 s / 10 s unchanged; tuning requires measured ordinary-use evidence.

## D-034 — M16.R.0261 adds one product CLI command that performs the native PARTY state-0 stop

**Status:** ACCEPTED by operator, 2026-12-22.

The AirPlay backend ends a session through one new CLI command in the 0261 payload (`party_stop_native`). Its handler calls the existing native `pbk_party_stop(0)` — the same producer used by the on-screen stop item and by the served `xParty` method (FunctionID 0x76) — so the accepted cleanup + HOME path (message 16 -> `pb_party_stop` -> `pb_send_msg_and_resume_home`) is reused, not reimplemented.

It is a deliberate stock change in the same line as the accepted ones (persistent root telnet, quiet global UART, selective `usb_print`/CLI TX, FRANK_OMNI ACL right0 in both `_search_tbl()` paths). It adds no source selection, no competing playback owner, no new identity. The existing CLI `party_stop` (message 22 -> `pb_party_stop_internal`) remains B1-only and is not used by the product.

Acceptance obligations: minimal auditable patch (handler + CLI table entry only); B2-B physical validation (`party_listener_start` -> `party_stop_native` -> normal UI/HOME, no `NOT.USE`, no stale audio); 0260 untouched; 0261 reserved.
