# Frank — Continuous Engineering Context

**Purpose:** permanent, incremental continuity history for the FrankenSony / Sony BDV-E2100 “Frank” project.  
**Status:** ACTIVE / MUST BE MAINTAINED WITH THE PROJECT  
**Canonical authority:** `docs/CANONICAL_STATE.md` remains the authoritative statement of current truth.  
**Repository authority:** GitHub `main` in `Allukardh/FrankenSony-Build-Lab` is authoritative. Google Drive remains archive / raw-history / large-binary bridge.

---

## 1. What this file is — and is not

This file exists so a future chat can understand **how the project arrived at the current state**, including successful routes, failed routes, interpretations, supersessions and the next discriminant, without reconstructing the project from raw chat transcripts.

It does **not** replace:

```text
docs/CANONICAL_STATE.md        exact current truth / accepted state
docs/airplay/DECISIONS.md      durable accepted/superseded decisions
docs/worklog/*.md              detailed evidence, reverse, offsets, captures and gate records
chat handoff worklogs          exact checkpoint when a conversation stops
README / ROADMAP / EVIDENCE    navigation and project-level indexing
```

This file preserves the missing layer:

```text
CANONICAL_STATE   = where we are
WORKLOG           = detailed evidence / how it was proved
DECISIONS         = what was accepted or superseded
HANDOFF           = exact point where a chat stopped
CONTINUITY_LOG    = how we got here and why the current route exists
```

### Required new-chat read order

```text
README.md
 -> docs/CANONICAL_STATE.md
 -> docs/FRANK_CONTINUITY_LOG.md
 -> current chat-handoff worklog
 -> only then the detailed worklogs needed by the active task
```

Do not reconstruct state from old chats before reading these files.

---

## 2. Maintenance contract

Whenever any of the following occurs:

- a meaningful physical experiment;
- an important static-reverse finding;
- a route is closed, rejected or superseded;
- an architecture/product decision changes;
- a gate changes state;
- the next discriminant changes;
- a physical observation changes the interpretation of an earlier test;

perform the documentation update in this order:

```text
1. update/create the authoritative detailed worklog/evidence;
2. update docs/CANONICAL_STATE.md if current truth changed;
3. append/update the relevant entry in docs/FRANK_CONTINUITY_LOG.md;
4. update docs/airplay/DECISIONS.md when a durable decision changed;
5. update the active chat handoff only when the continuation checkpoint changes;
6. keep README / ROADMAP / EVIDENCE_INDEX aligned when navigation/status changed.
```

Every continuity entry should distinguish, where applicable:

```text
OBSERVED
STATIC REVERSE / PROOF
INTERPRETATION
DECISION
NEXT DISCRIMINANT
```

Never silently promote `INTERPRETATION` to `OBSERVED` or `STATIC PROOF`.

---

## 3. Current snapshot — 2026-09-15

```text
Device                            Sony BDV-E2100 “Frank”
Accepted firmware                 corrected M16.R.0260 FRANK_OMNI
Gate A                            PHYSICAL PASS / CLOSED
Gate B1 internal PARTY lifecycle  PHYSICAL PASS / CLOSED
Native PARTY media-29 UI          STATIC + PHYSICAL PASS
Gate B2                           ACTIVE
Gate C                            BLOCKED
M16.R.0261                        reserved for AirPlay integration after B2/C
```

Current AirPlay product architecture:

```text
iPhone / AirPlay Classic
 -> Shairport Sync 5.5.1
 -> FrankenSony adapter/state machine
      -> native AUDIO(9) source ownership
      -> PCM to PB_MEDIA_AUDIO_PARTY = 29
      -> native Sony PARTY metadata/UI
      -> Sony master volume/mute policy
      -> native PARTY cleanup + PSESONY HOME on valid disconnect
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony SOUND EFFECT / DSP
 -> speakers
```

Current active engineering task:

```text
Gate B2-A:
reverse the complete normal Sony IFCON FUNCTION transaction
before issuing another physical source-switch command.
```

Current exact checkpoint:

```text
docs/worklog/2026-09-15-chat-handoff-gateB2-ifcon-function-command.md
```

---

## 4. NEVER RESURRECT WITHOUT NEW CONTRADICTORY EVIDENCE

The following routes/assumptions are closed, superseded or explicitly rejected. Do not rediscover them as if they were new.

```text
First failed 0260 artifact
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
 -> PHYSICAL FAIL / DO NOT USE

Older 0260 candidate
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
 -> SUPERSEDED / DO NOT USE

Time/password-derived right0 elevation helper
 -> superseded by native-session FRANK_OMNI toggle

Proc-mem / ptrace / devmem Gate A escalation
 -> closed; registry read path solved Gate A

EffectSound/AudMix as product AirPlay backend
 -> laboratory-only; rejected for product quality/SOUND EFFECT behavior

Classic AirPlay PIN/pairing hypothesis
 -> rejected for accepted Classic architecture; no synthetic user PIN

AirPlay manual-source-only policy
 -> superseded; product must automatically select AUDIO(9) on real playback

func_switch 9 as complete source switch
 -> PHYSICAL FAIL / CLOSED

func_sw20_input_switch 5 as complete source switch
 -> PHYSICAL FAIL / CLOSED

CLI party_stop as complete AirPlay disconnect/HOME teardown
 -> rejected; it is only internal PARTY stop + playback pause

Fake keys / FrankenSony keepalive for Auto Standby
 -> rejected; native PARTY lifecycle already participates in Sony power policy

Custom AirPlay player UI as primary presentation
 -> superseded by native PARTY media-29 UI; custom UI is fallback only
```

### Explicitly discarded evidence

The operator explicitly ordered this capture ignored:

```text
saida(20260915-004219)
```

Do not hash, cite, classify, compare, promote or use it as evidence unless the operator explicitly reopens it.

---

# CONTINUITY TIMELINE

## 5. Historical accepted foundation — M16.R.0259

### OBSERVED / ACCEPTED

M16.R.0259 became the reset-proof baseline:

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

It established:

```text
persistent root telnet
quiet UART architecture
persistent Sony CLI
AC cold-boot survival
Factory Init survival
```

### DECISION

0259 is historical accepted foundation, not the active AirPlay product version.

### NEXT DISCRIMINANT AT THE TIME

Improve Sony CLI/access ergonomics without breaking the reset-proof baseline.

Detailed history: see the 0259/0260 worklogs and `patches/cli-omni/`.

---

## 6. M16.R.0260 — selective CLI + FRANK_OMNI

### DESIGN DECISION

M16.R.0260 would optimize the native Sony CLI while preserving 0259 behavior:

```text
normal login -> right5 / boot
omni         -> right0 / FRANK_OMNI
omni again   -> right5 / boot
```

No second password, timestamp challenge, host helper or persistent NAND/fast-init state.

Selective output architecture:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0    -> original write(fd,buffer,len)
usb_print fd<0     -> SerPrintStr(buffer)
d_diag_printf      -> normally quiet
```

### FAILED FIRST 0260

First 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

Physical behavior showed the OMNI path was incomplete.

### STATIC ROOT CAUSE

Only the late `_search_tbl()` ACL path had been patched. The early ACL block remained stock.

Corrective accepted design patched right0-universal behavior in both search paths while preserving rights1..7 semantics.

### ACCEPTED CORRECTED 0260

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted component hashes:

```text
bdpprog SHA256  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs SHA256   5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin SHA256    bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel SHA256   1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Physical acceptance:

```text
omni -> FRANK_OMNI
omni -> boot
```

A one-time immediate post-login `whoami -> Invalid command` was isolated as a short settling/timing quirk: second `whoami` works, `omni` works immediately, waiting >5s removes the symptom.

### DECISION

M16.R.0260 corrected replacement is the active accepted physical firmware. Do not reopen CLI/OMNI without contradictory evidence.

Primary record:

```text
docs/worklog/2026-09-14-m16r0260-physical-acceptance.md
```

---

## 7. AirPlay Classic transport baseline

### OBSERVED / ACCEPTED

Shairport Sync 5.5.1 Classic became the protocol baseline.

An old Apple-Challenge/TLS stall was fixed by explicitly using `/dev/urandom` in the mbedTLS build.

Protocol TEST5 established stable Classic behavior including:

```text
connect
pause/resume
seek
clean disconnect
immediate reconnect
```

Real PCM characteristics:

```text
44.1 kHz
S16_LE
stereo
```

### CLOSED HYPOTHESES

Classic does not require a synthetic user PIN in the accepted architecture. The mbedTLS presence did not imply a PIN workflow.

### DECISION

Keep Classic stable first. AirPlay 2 waits until the native Sony Classic integration is complete.

---

## 8. EffectSound/AudMix route — useful laboratory proof, rejected product backend

### OBSERVED

The old route:

```text
AirPlay -> Shairport -> stdout -> feeder -> EffectSound/AudMix ring -> DSP
```

could carry audible PCM.

### PHYSICAL PRODUCT PROBLEM

TEST6.1 did not reproduce native Sony SOUND EFFECT/SOUND MODE behavior or desired quality.

### DECISION

EffectSound/AudMix remains useful laboratory evidence only.

Product ingress must converge **upstream of Sony global processing**, like a real source.

### NEXT DISCRIMINANT

Find a Sony-native input path that participates in the normal playback owner/DSP pipeline.

---

## 9. Native PARTY architecture selected

### STATIC REVERSE / PROOF

Sony defines:

```text
PB_MEDIA_AUDIO_IN    = 25
PB_MEDIA_AUDIO_USB   = 28
PB_MEDIA_AUDIO_PARTY = 29
```

PARTY reaches common AudioIn/CFA/MPC playback and supports LPCM stereo/16-bit.

Native sample-rate enum:

```text
0 = 32000
1 = 44100
2 = 48000
```

PARTY avoids selecting a physical input while retaining normal Sony playback ownership.

### DECISION

Accepted product ingress:

```text
Shairport PCM -> native PARTY AudioIn -> Sony DSP/SOUND EFFECT -> speakers
```

Use the already-running Sony playback owner; do not create a duplicate MPC owner.

---

## 10. AirPlay product behavior frozen before firmware integration

### DECISIONS

Accepted receiver semantics:

```text
discovery/pre-connect          -> do not steal source
real playback activation       -> automatically select AUDIO(9)
already AUDIO                  -> no redundant switch
pause                          -> stay AUDIO
seek/flush/track gap           -> stay AUDIO
clean disconnect               -> HOME only if AirPlay still owns AUDIO
manual source/HOME             -> user wins immediately
new sender / fast reconnect    -> avoid HOME flash
network/sender death           -> cleanup; HOME only if ownership remains
AirPlay volume/mute            -> Sony master control when practical
SOUND EFFECT                   -> never changed by AirPlay
Classic sender policy          -> conservative single-active-session baseline
```

Wake-on-AirPlay is not required.

### AUTO STANDBY

Static reverse proved PARTY init/uninit participates in native Sony Auto Standby/power status.

### DECISION

No fake periodic key, custom keepalive or parallel standby timer.

---

## 11. Native Sony PARTY UI selected

### STATIC REVERSE / PROOF

Both normal Sony display paths explicitly branch on media 29:

```text
pb_normal_display
pb_normal_first_display
```

The PARTY branch reaches:

```text
pb_normal_basebar_display
pb_normal_show_party_mode_id
pb_normal_show_party_wgt(1)
pb_party_mode
```

Native PARTY UI/update functions exist for:

```text
title
artist
album
device/singer name
channel/bitrate
playback state/icon
current time
total time
progress/timebar
```

Shairport metadata maps naturally:

```text
minm -> title
asar -> artist
asal -> album
astm/prgr -> time/progress
caps/pbeg/prsm/pend -> state/icon
snam -> sender/device candidate
pvol -> Sony master volume/mute policy
```

Cover art (`PICT`) exists on the AirPlay side but no native PARTY artwork sink has been proved.

### DECISION

Primary presentation = Sony native PARTY UI. Custom FrankenSony player UI is fallback only.

---

## 12. Gate A — source identity

### OBSERVED / PHYSICAL PASS

Registry ID 95 is `FUNCTION_OF_SYSCON`.

Physical identities:

```text
TV    = 0x04
AUDIO = 0x09
```

Read-only CLI:

```text
setreg_rw r FUNCTION_OF_SYSCON
```

### DECISION

Gate A CLOSED. No ptrace/proc-mem/devmem escalation required.

---

## 13. Gate B1 CLI-tree preflight

### INITIAL WRONG ASSUMPTION

A shell-like `playback party ...` route was invalid.

### STATIC + PHYSICAL CORRECTION

Exact native hierarchy:

```text
root -> app -> playback -> party
```

Preflight capture:

```text
saida(20260914-220513)
size    8888
MD5     1bfd573c5388784c19a1034fea3e3c13
SHA256  1370d3171b7e1105602f45a5f1d93176397f423bb90db83e79c15a5dda379565
```

Physically visible controls included:

```text
party_listener_start
party_singer_start
party_stop
get_party_state
party_set_sample_rate
party_data_send
party_set_total_time
party_set_cur_time
party_set_title
party_set_artist
party_set_album
...
```

`party_data_send` remained prohibited in B1.

### STATIC CLI NAVIGATION PROOF

Accepted 0260 `bdpprog` proved Sony CLI supports:

```text
cd /
cd ..
```

### DECISION

CLI-tree preflight PHYSICAL PASS / CLOSED.

---

## 14. Gate B1 — zero-PCM native PARTY lifecycle and UI

### PHYSICAL OBSERVED

With AUDIO manually selected:

```text
party_set_sample_rate 1
party_listener_start
```

caused the plain AUDIO screen to change to native Sony PARTY presentation **before any PCM**.

Observed TV presentation:

```text
upper-left:  musical-note icon + PARTY Host
upper-right: musical-note icon + Main + S24.6Mbps
```

The fixed `PARTY Host` label was traced to the Sony PARTY mode UI resource and is not proof that listener start became singer/host mode.

A valid intermediate capture:

```text
saida(20260915-005815)
size    6652
MD5     b1a0e27069d2ea93ec495c45661649a2
SHA256  971bdefd36ae7a1e8524bdd0950fe7f8e48e8a1caf882c025acae27be4203c92
```

### LOGGER NUANCE

`log_stop` was active, but `get_party_state` could remain textually silent because it uses `c_dbg_stmt`, which has an independent filter from the diagnostic path exposed by `log_stop`.

Do not patch firmware just to expose this string.

### PHYSICAL STOP / RESTART PROOF

`party_stop` caused PARTY UI elements to disappear while `FUNCTION_OF_SYSCON` remained `0x09`.

A subsequent `party_listener_start` succeeded and the UI reappeared; another stop cleared it again.

Final accepted B1 capture:

```text
saida(20260915-015218)
size    13047
MD5     d286e64d1e952ffa59e064b5fa328436
SHA256  4a2691f94f3c92229ff585a0f0f1f46b3424503818bd691b3dcd654f2ef4f2dd
```

Static lifecycle invariants + successful physical restart prove effective internal sequence:

```text
IDLE -> LISTENER -> IDLE
```

No PCM was sent.

### DECISION

Gate B1 internal PARTY lifecycle = PHYSICAL PASS / CLOSED. Native PARTY UI = STATIC + PHYSICAL PASS.

Primary detailed record:

```text
docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md
```

---

## 15. Crucial B1 scope correction — CLI `party_stop` is not product teardown

### LATER PHYSICAL OBSERVED

After laboratory PARTY tests, the operator observed an abnormal control state:

```text
HOME would not return normally
FUNCTION could still cycle inputs
NOT.USE appeared during some control attempts
```

### STATIC REVERSE / PROOF

The CLI stop path ends with:

```text
_playback_cli_party_stop
 -> pb_party_send_stop_internal_msg
 -> pb_party_stop_internal
 -> media/widget/internal cleanup
 -> a_amb_pause_app("playback")
```

There is **no** `PSESONY` resume in this CLI path.

### INTERPRETATION

The internal PARTY lifecycle had correctly returned to IDLE, but application ownership had not completed a product-level HOME handoff.

This is a playback/PSESONY ownership issue, not evidence that PARTY remained internally active.

### DECISION

```text
party_stop as internal PARTY lifecycle primitive   ACCEPTED
party_stop as product AirPlay disconnect           REJECTED
```

Native product teardown is instead the Sony PARTY HOME path:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

This B2-B architecture is statically resolved; physical validation remains pending.

Primary record:

```text
docs/worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md
```

---

## 16. Gate B2-A route 1 — `func_switch 9` CLOSED

### CLI DISCOVERY HISTORY

An initial incorrect assumption placed `func_switch` under `app -> misc`; physical CLI returned `Invalid command`.

Static correction + physical help proved the real tree:

```text
root -> psesony
```

and entry:

```text
func_switch(func): function_switch [type]
```

The operator initially entered the session while still on AUDIO (`0x09`), then manually changed to TV; the valid starting condition was confirmed as `0x04`.

### STATIC REVERSE

```text
func_switch 9
 -> a_atoi(argv[1])
 -> d_ifcon_set_target_function(9)
```

This writes the TARGET_FUNCTION layer, not the whole source-change transaction.

### PHYSICAL OBSERVED

From TV:

```text
FUNCTION_OF_SYSCON before   0x04
func_switch 9               accepted silently
screen                      stayed TV
FUNCTION_OF_SYSCON after    0x04
```

### DECISION

```text
TARGET_FUNCTION alone != complete Sony source transition
func_switch 9 = PHYSICAL FAIL / ROUTE CLOSED
```

Do not retry or “complete” it by blindly adding a direct SYSCON setter.

Relevant captures/worklogs include `saida(20260915-022725)` and `saida(20260915-023433)`.

---

## 17. Gate B2-A route 2 — `func_sw20_input_switch 5` CLOSED as real source switch

### STATIC REVERSE / PROOF

The same physical `psesony` table exposes:

```text
func_sw20_input_switch [InputFunction]
```

Decoded mapping:

```text
InputFunction 0 -> FunctionStatus 4 = TV
InputFunction 2 -> FunctionStatus 6 = HDMI1
InputFunction 3 -> FunctionStatus 7 = HDMI2
InputFunction 5 -> FunctionStatus 9 = AUDIO
```

Unlike the target-only setter, SW20 enters a real AudioIn/playback path through functions including `func_sw20_input_start()` and playback target processing.

### PHYSICAL OBSERVED

Command:

```text
func_sw20_input_switch 5
```

Capture:

```text
saida(20260915-025056)
size    679
MD5     cc9ead8776d785dc3f9e4c6db100f895
SHA256  5ac7b079ec4da7e5eed8c2568891bae2008293819f7b1929c8f093393ba3913d
```

Result:

```text
TV screen                 -> AUDIO presentation
front-panel selected input   remained TV
FUNCTION_OF_SYSCON           remained 0x04 / TV
```

### INTERPRETATION

SW20 changes/re-enters the playback/UI AudioIn layer but does not commit the real Sony selected function.

A very important side observation occurred: after this command, the earlier abnormal HOME/`NOT.USE` condition disappeared, FUNCTION cycling behaved normally, and HOME worked again.

This strongly supports that SW20 re-entered a normal playback target and re-synchronized playback/UI/key ownership. This is an interpretation supported by behavior + reverse; no single internal “stuck” flag has been proved.

### DECISION

```text
SW20 AudioIn/playback/UI transition      PHYSICAL YES
SW20 real source FunctionStatus switch   NO
func_sw20_input_switch 5 source route    PHYSICAL FAIL / CLOSED
```

Do not resurrect it as the real B2-A solution.

---

## 18. Gate B2-A current problem — full IFCON FUNCTION transaction

### WHAT THE TWO FAILED ROUTES TAUGHT US

Sony source handling is layered:

```text
TARGET_FUNCTION request
playback/UI AudioIn target
FunctionCommand
FunctionStatus
FunctionFactor
FunctionCmdReply
SYSCON/IFCON ownership
VFD/front-panel state
final UI callbacks
```

Changing one layer does not necessarily change the others.

### STATIC SURFACE ALREADY IDENTIFIED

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

Known reply semantics found so far:

```text
0 = Invalid
1 = Syscon Success
2 = Syscon reject the command
3 = Syscon fail change own Function for some reason
```

### CURRENT WORKING HYPOTHESIS

A normal physical/remote FUNCTION change is an IFCON command/reply/state-machine transaction rather than a single setter.

Expected conceptual sequence to prove or correct:

```text
FunctionCommand generation/acquisition
 -> host callback/dispatch
 -> FunctionCommand -> target FunctionStatus mapping
 -> playback/UI transition
 -> command reply
 -> effective SYSCON FunctionStatus commit
 -> VFD/front-panel update
 -> function-changed callbacks / final UI synchronization
```

### CRITICAL QUESTION

Determine whether Sony exposes a host/software-initiated native request primitive that starts the same complete transaction as physical FUNCTION selection, or whether normal switching is fundamentally initiated by IFCON/SYSCON and only acknowledged/processed by the host.

### DECISION

No new physical source-switch command until the transaction is statically coherent enough to define a **new single discriminant**.

Do not promote isolated primitives merely because they look powerful:

```text
d_ifcon_set_target_function(...)
func_sw20_input_start(...)
d_ifcon_set_function_syscon(...)
```

`d_ifcon_set_function_syscon()` may be a legitimate stage, but its real order/context must be proved first.

### NEXT PHYSICAL PASS CRITERIA

A future B2-A PASS requires simultaneous agreement:

```text
screen/UI              AUDIO
front-panel/VFD        AUDIO
FUNCTION_OF_SYSCON     0x09
HOME/FUNCTION controls normal
no NOT.USE limbo
no PARTY start
no PCM
```

If UI/VFD/registry disagree, stop and return to reverse.

Exact continuation checkpoint:

```text
docs/worklog/2026-09-15-chat-handoff-gateB2-ifcon-function-command.md
```

---

## 19. Gate B2-B — native HOME/product teardown

### STATIC PASS

Sony's native PARTY HOME path is resolved:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

### PRODUCT MEANING

```text
AirPlay owns AUDIO + PARTY
 -> clean session end
 -> native PARTY cleanup
 -> playback relinquishes ownership
 -> Sony PSESONY HOME resumes
```

The selected FunctionStatus may remain AUDIO(9) while HOME/XMB resumes; HOME is application/UI ownership, not necessarily another function number.

### DECISION

Accepted teardown architecture. No synthetic HOME key for production. No `party_stop` + guessed second action.

### NEXT DISCRIMINANT

Physical B2-B only after B2-A real source activation is understood, so the test begins from a clean intentional state.

---

## 20. Gate C — intentionally blocked

No controlled PCM has yet been sent through the accepted PARTY path during B1/B2.

Only after B2 closes:

```text
LPCM stereo
16 bit
44.1 kHz
```

Gate C must validate:

```text
correct speed/pitch
speaker distribution
Sony SOUND EFFECT behavior
source isolation
clean stop/flush
no stale audio
accepted source lifecycle
```

Synthetic metadata/UI tests may follow lifecycle/audio stability; live Shairport metadata wiring follows native-path acceptance.

---

## 21. Physical state at current handoff

After the SW20 experiment, operator report:

```text
FUNCTION input cycling works normally
NOT.USE condition disappeared
HOME can be reached again
```

Do not assume a specific currently selected FunctionStatus from that report.

Important accepted fact: the abnormal post-laboratory ownership state is no longer observed.

Preserve this normal state. Do not issue another experimental source-switch command until the IFCON transaction reverse is complete.

---

## 22. Current restart package

A new chat should begin with:

```text
README.md
docs/CANONICAL_STATE.md
docs/FRANK_CONTINUITY_LOG.md
docs/worklog/2026-09-15-chat-handoff-gateB2-ifcon-function-command.md
```

Then consult, only as needed:

```text
docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md
docs/worklog/2026-09-14-gateB2-native-source-home-static-preflight.md
docs/worklog/2026-09-14-gateB2-audio-target-only-fail-sw20-next.md
docs/worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md
docs/airplay/DECISIONS.md
docs/EVIDENCE_INDEX.md
docs/ROADMAP.md
```

Do not repeat closed probes merely to recreate context.

---

## 23. Continuity update template for future entries

Append future milestones using this compact shape:

```markdown
## YYYY-MM-DD — <gate / milestone / topic>

### OBSERVED
<physical/runtime facts only>

### STATIC REVERSE / PROOF
<binary/code/document facts only>

### INTERPRETATION
<explicit inference; do not present as fact>

### DECISION
<accepted/rejected/superseded route>

### NEXT DISCRIMINANT
<single next question/test that can change the state>

### EVIDENCE
<worklog, capture, hashes, commit or artifact pointer>
```

If a field does not apply, omit it rather than inventing content.

---

**Current end-of-log checkpoint:** Gate B2-A IFCON FunctionCommand transaction reverse. No further physical source-switch probe until a new discriminant is statically derived.


## 2026-12-03 — continuity modernization / B2 resume audit

**OBSERVED (repository):** main 0ddaed905762f8c1f6f84d50a2bd4f6e7c5f483e, complete 108-blob inventory; compared 0260 physical and misleading 0261 corrective branch trees, differences documentary only. Drive search did not expose exact ELF/ZIP. No physical test or new disassembly.

**INTERPRETATION:** September gate ordering and accepted baseline remain coherent; no evidence for restarting or promoting an older branch. Full source/binary audit incomplete.

**DECISION:** D-024 portable Nexus-style continuity, standing offline autonomy, single live cursor. Historical checkpoint preserved, no gate changes. START_HERE + CHAT_HANDOFF replace old startup navigation, history stays incremental under D-023.

**NEXT DISCRIMINANT:** exact binary access and verified IFCON transaction reverse; not a physical experiment.

**EVIDENCE:** [resume audit](worklog/2026-12-03-resume-audit-ifcon.md); [live cursor](CHAT_HANDOFF.md).

## 2026-12-03 — B2-A static reverse advances to XIF client boundary

**STATIC:** Stock 0257 bdpprog recovered, exact SHA256 verified. IFCON command event 77 dispatches command+factor through PSESONY observer to XIF client event 39. Playback refresh, command reply (RM 0x1ba) and status request (RM 0x1ac) are distinct. No new physical result.

**INTERPRETATION:** Split stages support the prior failures; normal orchestration is unresolved at client boundary, not evidence for a direct setter or sole IFCON initiation.

**NEXT:** Resolve XIF client consumer, mapping, order, initiator and acknowledgement/VFD. Compare accepted 0260 binary. Keep zero PCM, no source-switch test.

**EVIDENCE:** [IFCON/XIF reverse ledger](worklog/2026-12-03-gateB2-ifcon-xif-dispatch.md); current CHAT_HANDOFF.

## 2026-12-03 — Reversa Frank 09 historical reconciliation

Operator supplied original export to recover decision context, not resume outdated instructions. Manifest checked, original logs rechecked, operator messages and alternate trajectories reviewed. Gate A native registry proof, B1 scoped internal lifecycle and B2 failures agree with the current record. Both embedded ELF copies are stock 0257. Raw CLI table plus fresh stock check confirms SW20 command/status diagnostic notification callbacks use slots +4/+0 of the same observer table; do not run them as source switches. Product nuance: no fixed volume reset, no active_end -> HOME, conservative competing-sender policy and native standby; future Spotify/DLNA not current scope. Historical B4/wake proposal superseded; ownership/manual override must not be lost. [Source/decision index and proof limits](worklog/2026-12-03-reversa-frank-09-reconciliation.md). Current XIF client frontier unchanged.

## 2026-12-03 — native FunctionService and XMB route

[Native FunctionService and XMB transition](worklog/2026-12-03-gateB2-native-functionservice-state-machine.md): client consumer and state machine traced. Ordinary XMB application startup is the new host-origin candidate. The source transition controller produces a function-change message consumed by FunctionService; the player separately enters native playback. App descriptor, queue, ownership context, completion and rollback remain unproved. No new physical test, PCM or build. Accepted corrected 0260 identity comparison pending.

## 2026-12-03 — accepted firmware recovery

[Accepted 0260 binary recovery](worklog/2026-12-03-accepted-0260-binary-recovery.md): both original ZIPs supplied by operator. Suffix _2 is exact corrected physical PASS; unsuffixed is exact superseded physical FAIL. ZIP CRC, all accepted member hashes, inner 4.bin/rootfs/kernel/bdpprog verified locally. All four native X2 components used in prior reverse match accepted firmware byte-for-byte. Accepted and failed bdpprog differ in 12 actual bytes confined to documented 32-byte correction region; stock vs accepted differs in 151 bytes in 41 contiguous runs. No device actions.

## 2026-12-03 — native startup admission and ordering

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


## 2026-12-03 — libdaemon example portability correction

Avahi qualification run 47236075663/job 144715429005 FAILURE at ee56164a80407ac311b02fe0c77a6b84a6ed1059. Host tools, D-Bus/Expat requalification, setpgrp target smoke, pinned libdaemon tarball, configure and actual static archive compilation passed. Recursive make stopped in examples/testd.c:26:10 because musl lacks nonportable sys/unistd.h. Library install and Avahi build not reached. Corrected only that example include to POSIX unistd.h, require exact single preimage, retain unified diff and full example build; no library code, version, toolchain or runtime acceptance changes. Readback exact and inverse replacement verifies only scoped addition at c994451d0210a7ca694a2fc9487cda8cf9bff1e1. Artifact 15787638751, 79131 bytes, provider SHA256 acce4105a8248b7772c094446b73dcd97c4223ad39149818eb7590a52760c411, expires Dec18 UTC; logs and metadata reviewed, ZIP not downloaded. Retry pending, no local compile or device action. [Failed run](https://github.com/Allukardh/FrankenSony-Build-Lab/actions/runs/47236075663).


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

## 2026-12-04 — Parallel CI #23 PASS

[Qualification and promotion evidence](worklog/2026-12-04-parallel-ci-promotion.md). Four independent prerequisite jobs plus final integrated job approved, no change in product gates. Native legacy Avahi recovery reconfirmed; next native legacy crypto, independent wire/resource/privilege qualification and independent B2-A trace. Main-trigger promotion prepared; exact main CI required. No physical action or firmware change.

## 2026-12-04 — Native legacy RSA qualification PASS

CI #26 run 47395885514 exact 11d60619adeb07f766ea0c1ccd3debd1ad3ca34a, all five jobs SUCCESS. Final job 145262943754 native Linux 2.6.35 ARMv6 no-NIC guest: valid mathematical RSA-OAEP wrapped 15-byte key rejected with 456 before UDP allocation; 16-byte key accepted, exclusive session and clean teardown/UDP release; independent host OpenSSL recovered exact 32-byte challenge/IP/RAOP identity/padding; guest runtime exit 0, QMP controlled exit, zero PCM. Prior runtime regressions preserved. Artifact 15874590845 size 103761 service SHA256 bd541cce0d57a8c1830236a329664406b6919d46d9b79eb636f4447823f89e72 (not independently downloaded/rehashed). MPFR official/fallback download passed with unchanged pin. Promote the three tested technical files onto current main without dropping intervening documentation, restoring main-only trigger. New exact-main CI required. Remaining legacy independent wire and resource/privilege qualification; native B2-A/B2-B open and C blocked. No Sony firmware deployment, physical action or audio.

## 2026-12-04 — Native legacy independent Ethernet PASS

CI #27 47397276068 exact main 88a03a8dd0df052997a789a7fed17c18a89bbc2e all five jobs SUCCESS. CI #28 47397652453 exact 7a181d9826ca78f6329b041ac490385d3d804759, all five jobs SUCCESS; final job 145268933956 logs confirm original no-NIC ABI, lifecycle, Avahi recovery, native RSA and zero PCM; second isolated RealView Ethernet boot independent host PTR/SRV/TXT/A resolution (192.0.2.1:5000, ch=2 ss=16 sr=44100) and RTSP OPTIONS to discovered address, peer acknowledgment and controlled guest exit, zero PCM. Artifact 15873862922 size 112879 service-reported SHA256 3403d25b2e7710093e93270ad4d5e25a0a262733a7ed7eac41d1bf278deef9bc; not independently downloaded/rehashed. No physical Sony NIC/DSP proof. No-NIC receiver RSS snapshots 1028/1040/1052/1180 KiB, threads 6 throughout; VmSize 51704/51704/51768/51768 KiB, not peak/leak/physical resource proof. Next: bounded repeated control resource and privilege qualification, independent B2-A native reverse still open; B2-B open and C blocked. Promote exact four technical files to current main with main-only trigger, retaining intervening documentation. New exact-main CI required. No physical action, deployment or PCM.

## 2026-12-04 — Legacy receiver bounded resources and restricted UID PASS

CI #29 47399113832 exact main a7a551b5960f334c9721cc7553ebfc8233b3b4c2 all five jobs SUCCESS. CI #30 47399303857 exact 282944276e28b36168863bb5e8381ef826fc0cc5, all five jobs SUCCESS; final job 145274691814. Root receiver warmed baseline plus 12 control cycles (TEARDOWN/FIN/RST), all 13 settled samples FD=7 threads=6 VmSize=51768 KiB RSS=1176..1188 KiB; restricted receiver UID/GID 29998 all four identities, no supplemental groups, CapInh/CapPrm/CapEff all zero, registration and six control cycles plus baseline all seven samples FD=7 threads=6 VmSize=51704 KiB RSS=1032..1044 KiB. Prior RSA, zero PCM, independent Ethernet and controlled halt retained. Artifact 15873904462 size 114505 service SHA256 015840e1c5b5e8d9cb1ae2d3d5abd76f49ad54db8afea2202653bcd0978d4438; not independently downloaded/rehashed. Scoped no-NIC non-root receiver control qualification, not encrypted streaming, not full non-root stack (bus/Avahi lab root), not physical budget/peak/leak proof. Promote exact two technical files with main-only trigger and preserve existing documentation. New exact-main CI required. Initial receiver control qualification in lab complete within stated scope; next critical path native B2-A initialized framework message implementation and legitimate software-origin producer, then B2-B cleanup; Gate C remains blocked. No PCM/device/deployment.

## 2026-12-04 — B2-A native message router admission traced

[Static evidence](worklog/2026-12-04-b2-native-message-router-admission.md). Rehashed private Sony modules; actual xMessage interface table, singleton Send -> mutex-protected queue, separate ProcessQueue -> registered callback, and native timer software producer identified. Enqueue 0 is not callback delivery or source completion. Next actual queue pump thread binding, legitimate ASM demander, same-player and rollback; no new physical discriminator. CI #31 run 47401051647 main consolidation in progress at inspection. B2-A/B2-B open, C blocked. No hardware or PCM.

## 2026-12-04 — Native main loop and transition admission traced

[Static evidence](worklog/2026-12-04-b2-main-loop-transition-admission.md). CI #31 exact f8e002333b3d92c3fa274363e4dc2024e8ab9f3b SUCCESS all five jobs. X2_main actual loop invocation, recorded native main-thread identity, SystemManager conditional forwarding, controller request bookkeeping/current-player checks and native PostFunctionChangeRequest identified. Queue pump caller and legitimate AirPlay demander, already-active branch semantics and rollback still pending. No new physical discriminator; B2-A/B2-B open C blocked. No PCM, firmware changes or new CI.

## 2026-12-04 — B2-A native queue pump caller resolved

[Static evidence](worklog/2026-12-04-b2-framework-message-pump.md). xFw initializes actual xMessage dependency, registers slot-0 callback 0x23bb4c, dispatches interface +4 at 0x23bcac after framework mutex release. ASM independently registers its update in slot 0. Both connected to X2_main native loop; no inferred ordering from registration third argument. Next legitimate application requester, current-player branch and completion/rollback. No physical discriminator selected; B2-A/B2-B open C blocked. No new CI, PCM, hardware or firmware change.

## 2026-12-04 — Native function-message consumer and already-active player resolved

[Static evidence](worklog/2026-12-04-b2-native-function-message-and-same-player.md). Rehashed two local Sony modules. Matching SystemManager post and FunctionService registration/handler -> mapped XIF status -> native setter; actual input-player already-active branch calls SYSCON setter then playback input switch, with HOME/EXCEPTION on switch failure. Distinct enums mapped, no guessed commands. Native FunctionService legitimate existing software origin identified, not AirPlay identity. Next trace stub +0x11c downstream and descriptor provenance, effective IFCON/VFD completion and failure/manual override. B2-A/B2-B open C blocked. No CI, hardware, PCM or firmware changes.

## 2026-12-04 — Concrete XIF Info client and result boundary resolved

[Static evidence](worklog/2026-12-04-b2-xif-stub-result-boundary.md). Locally rehashed Sony modules; constructor Info stub +0x2c -> vtable +0x11c -> concrete synchronous XIF setter, independent IFCON and SYSCON getter functions, transport return versus output result distinguished. IFCON-changed observer in FunctionServiceRel is log-only; not a completion barrier. Next actual service-side Info dispatch, hardware commitment, authorized origin and rollback/manual override. No new CI, physical operation, firmware change or PCM. B2-A/B2-B open, C blocked.

## 2026-12-04 — Info server and readback domains distinguished

[Static evidence](worklog/2026-12-04-b2-info-server-readback-domains.md). Recovered and rehashed stock 0257 bdpprog; exact accepted ZIP search no match this round. Prior accepted audit corroborates setter nonpropagation. Reverified Info/CInfo server wrapper, lower status/registry write, SYS getter registry/cache fallback, IFCON event-cache getter, and separate direct RM current-function GET candidate with distinct return contract. New observations stock-only pending exact accepted comparison. Next direct-get callers/provider/freshness, authorized requester and rollback/manual override. No physical discriminator selected, no new CI, firmware changes or PCM. B2-A/B2-B open C blocked.

## 2026-12-04 — Native IFCON direct read kernel boundary mapped

[Static evidence](worklog/2026-12-04-b2-ifcon-rm-kernel-readback.md). Recovered private stock rm.ko, locally rehashed; actual bdpprog rm_usr_get -> /dev/rm ioctl -> kernel _i4RmGet -> provider callback and distinct transport/provider result mapped. No direct aligned ARM B/BL caller of d_ifcon_get_current_function found; indirect/Thumb/external not excluded. No exact response-length or freshness proof; provider identity/registration pending. New server/driver observations stock-only pending accepted comparison. No diagnostic seam authorized, B2-A/B2-B open C blocked. No CI, hardware, firmware or PCM.

## 2026-12-04 — IFCON provider readback is an input-buffer observation

[Static evidence](worklog/2026-12-04-b2-ifcon-provider-input-buffer.md). Recovered/rehashed stock bdpdrv.ko. Normal handle component 0x187 matches IFCON descriptor and GET callback. Resource 0x113 checks capacity >=4, sets returned size 4 and reads input-buffer byte +0x43; command getter reads +0x6b. No fresh physical query/correlation. Hardware ISR writes input bytes and signals native processing; model-dependent shadows and event counter changes identified. Exact accepted module/target branch/fresh-frame correlation still pending. Demote direct GET to additional buffer observation, not independent physical commit. Next authorized app origin, native failure/manual override and target completion; B2-A/B2-B open C blocked. No new CI, hardware, firmware changes or PCM.

## 2026-12-04 — IFCON outbound queue and target-only static no-op

[Static evidence](worklog/2026-12-04-b2-ifcon-outbound-queue-dispatch.md). Rehashed actual stock ELF/module. Target resource dispatch reaches message type whose normal queue-table entry only returns; separate SYSCON status/factor/reply paths modify output fields. ifcon_send_msg discards queue-send return, provider branches return zero. Historical full rootfs audit supports driver preservation, not fresh accepted comparison. Target-only route stays closed; no direct setter combination, no physical discriminator. Next legitimate native requester, manual override and source/cleanup completion. B2-A/B2-B open C blocked. No CI, hardware, firmware or PCM.

## 2026-12-04 — Native command admission and pending/active separation

[Static evidence](worklog/2026-12-04-b2-native-command-admission-pending-vs-active.md). Actual rehashed FunctionService and stock executable disassembly: native function-enabled policy, separate pending/active triples and menu deque; manual accepted commands replace pending, not proved immediate preemption; engagement/activation filters match app/requestor/state but no distinct per-request generation in inspected bodies. Standby readiness and timeout paths distinguished. No authorized external AirPlay origin found; next native software application requester and ownership-loss/cleanup. Proposed future session-generation guard, not implemented. New bdpprog evidence stock-only. B2-A/B2-B open C blocked; no new CI/hardware/PCM/firmware.

## 2026-12-04 — Native PARTY app-change notification and worker path

[Static evidence](worklog/2026-12-04-b2-party-native-app-change-worker.md). Recovered/rehashed stock xRendererActivator, xParty and xMediaRendererAdaptor. Actual framework app-change registration -> xParty interface +0x50 -> conditional native command 11 -> worker dispatch -> listener stop/cleanup candidate; app 14 has distinct no-stop classification, same-app source change remains unresolved. Native DMR listener transport entry separate from app-origin start, not authorized AUDIO acquisition. Worker instance binding, original notification producer, network player callback/app identity and actual cleanup completion pending. New modules stock-only pending exact accepted comparison. B2-A/B2-B open C blocked. No new CI, hardware, firmware or PCM.

## 2026-12-04 — Native network listener startup reference

[Static evidence](worklog/2026-12-04-b2-native-network-listener-startup-reference.md). Actual local disassembly/relocations of rehashed PARTY and renderer modules and newly recovered xMraPlugin. Closed PARTY worker vtable binding from actual Init; renderer plugin interface slot +0x4c matches startupListener, resolves native DLNA and xMBar runtime IDs via ASM, consults other app states, supports deferred startup via app-state callback/timer. Runtime plugin selection, callback identity and timing, authorized AirPlay origin, same-app manual override and physical cleanup remain pending. Stock archive only for new modules. B2-A/B2-B open C blocked. No hardware, PCM, new CI or firmware change.

## 2026-12-04 — Network plugin configuration and deferred callback verified

[Static evidence](worklog/2026-12-04-b2-network-plugin-selection-and-deferred-callback.md). Local rehashed modules; renderer loads configured MINT-X/xMRA/PluginName, no target configuration value recovered. Actual ASM interface relocation confirms request, app ID/state and callback registration/unregistration slots. Native state callback registration and timer message registration/queue path mapped; no measured delay, target selection or authorized AirPlay identity. Next exact configuration/descriptor, source ownership especially same-app and cleanup. B2-A/B2-B open C blocked; no CI, hardware, firmware or PCM.

## 2026-12-04 — PARTY application-change producer resolved

[Static evidence](worklog/2026-12-04-b2-party-app-change-producer.md). Actual local rehash/disassembly: transition ChangeEnvironment conditionally checks destination feature policy and calls SendAppChgParty -> SystemManager::PostPartyAppChgMessage -> matching renderer family1004/sub-ID500 -> xParty NotifyAppChg. Payload contains app IDs, with special PARTY parameter classification; target app14 parser returns without listener-stop queue command. No universal same-app source-loss detection established. Next native function/playback ownership-loss observation, actual cleanup and legitimate requester. Stock-only new executable/module evidence pending accepted comparison. B2-A/B2-B open C blocked; no hardware, PCM, firmware or new CI.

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

## 2026-12-09 — FunctionService XMB input focus consumer

[Detailed evidence](worklog/2026-12-09-b2a-functionservice-xmb-input-focus-consumer.md). Actual main 831b47c, named refs and CI #31 five jobs checked; exact accepted ZIP/BIT17 independently rehashed, ARM XMB input plugin extracted. Static producer group5000/sub100/payload8 matched conditional consumer registration and relocated callback in xMB_Plugin_Input; AUDIO branch finds status9 item and calls xMB slots0xc8/0xe8, separate from HandleItem event6 direct InputPlay. Callback removal mapped, no drain or final indirect activation/source proof. Next bind slots and preserve A01/A02 legitimate admission priority; B03 retirement pending. All 16 routes retained, B2-A/B2-B OPEN, C BLOCKED. No new source, CI dispatch, firmware, physical or PCM changes.

## 2026-12-09 — xMB focus interface slot binding

[Evidence](worklog/2026-12-09-b2a-xmb-focus-interface-slot-binding.md). Exact accepted ZIP/4.bin/BIT17 and modules rehashed. Actual xMB table0x48b4f0 bound by index request3 and relocations; slots0xc8/0xe8 resolve0x24d744/0x24e21c, category and item state/pending index with native broadcasts2/3/5/6/9. Input plugin inherited activation/selection callbacks empty, deactivation not empty. Message IDs distinct from HandleItem action6. Actual broadcast handler inventory/translation remains pending before focus classification; A01/A02 legitimate admission still critical. B03 independent retirement pending. All 16 routes retained. No source/CI/device/firmware/PCM change; B2-A/B2-B OPEN, C BLOCKED.

## 2026-12-09 — xMB navigation notification consumers

[Evidence](worklog/2026-12-09-b2a-xmb-navigation-notification-consumers.md). Retained exact ZIP/modules rehashed. Native plugin registrations and dispatch for messages2/6/9, launcher registrations2/6/5, actual xMBar vtable and update type8 item bookkeeping mapped. Separate HandleItem_Internal state/index and actual input vtable action6 -> InputPlay bound. No direct focus-to-play translation found in bounded paths; not exhaustive subscriber/connector proof. De-prioritize focus and return critical path to legitimate A01/A02 software-origin admission. A04 reference retained, 16 routes preserved; B03 retirement pending. No gate closure or code/CI/device/firmware/PCM change.

## 2026-12-09 — FunctionService registration and native loader lifetime

[Evidence](worklog/2026-12-09-b2a-functionservice-registration-loader-lifetime.md). Retained ZIP/modules rehashed, actual generic interface slot bound to four-byte BSS, seven message callbacks and distinct ASM token mapped; resume resets private variables. Module exit delegates to inherited XRelBase dependency unload, reverse 12-byte record walk; no explicit callback drain shown in bounded path. No new software admission; next real A02 requester context and descriptor/policy, A01 full transaction/same-app retained. All 16 routes preserved, B03 retirement pending. No source/CI/device/firmware/PCM change or gate closure.

## 2026-12-09 — native application name resolution and cached requester identity

[Evidence](worklog/2026-12-09-b2a-native-app-name-resolution-and-cached-identity.md). Fresh exact ZIP/4.bin/BIT17 extraction, four module hashes match. XAppBase constructor ID -1; InitDone resolves own name via ASM, ASC first then system static/dynamic case-insensitive lookup, caches result; no local missing-ID check before callback registration. Native DlnaRenderer subclass uses base lifecycle; request wrappers read cached ID, not name. Bounded static101-name scan no duplicate/frank/airplay. No demonstrated late-registration auto-refresh or new admission. Next native loader/registration ordering and supported class, A01/A02 same-app and permission retained. 16 routes preserved, B03 pending; no code/CI/device/firmware/PCM changes or gate closure.

## 2026-12-09 — native AppManager load and registration boundary

[Evidence](worklog/2026-12-09-b2a-native-appmanager-load-and-registration-boundary.md). Retained exact ZIP/modules rehashed. ASC descriptor-driven load binds xFw/xApp slots to native AppManager object lookup/IsQueued/LoadAsync, separate xAppInfo push and asynchronous consumer. loadApp returns1 independent of actual object readiness; LoadAsync returns -2 on queued success and certain rejection paths. Synchronous Load -> RegisterApp identified, async pending consumer and module attachment/InitDone order pending. Static101 records clarified:100 nonempty distinct names, final empty record. No eligible receiver class/admission yet. All16 routes retained, B03 pending; no code/CI/device/firmware/PCM changes.

## 2026-12-09 — native pending queue and application lifecycle callbacks

[Evidence](worklog/2026-12-09-b2a-native-pending-queue-and-app-lifecycle-callbacks.md). Retained exact ZIP/libX2/DlnaRenderer hashes verified. Worker -> AddPending -> xFw slot0/202 consumer -> RegisterApp or status3 unload; shutdown unblock not registration proof. XML native attachment calls module index1 before later object registration; DlnaRenderer subclass binds actual XAppBase six lifecycle callback registrations using cached own ID. Index1 distinct from index0 InitDone; internal loader order and registration success semantics pending. No eligible receiver admission yet. All16 routes retained, B03 pending; no code/CI/device/firmware/PCM changes.

## 2026-12-09 — native loader InitDone and callback admission

[Evidence](worklog/2026-12-09-b2a-native-loader-initdone-and-callback-admission.md). Retained exact ZIP/libX2/DlnaRenderer hashes verified. Normal typed loader waits dependencies Ready14, calls index0 entry1 (actual DlnaRenderer InitDone), checks negative return, publishes Ready14 before attachment index1. Six controller callback registrars reject missing descriptor with zero; XAppBase/attach do not aggregate/check all results. No source authority from Ready or registration. Next native descriptor classes/registration producers and legitimate demander-preserving admission/same-app, not more generic loader tracing. All16 routes preserved, B03 pending. B2-A/B2-B OPEN, C BLOCKED. No code/CI/device/firmware/PCM changes.

## 2026-12-09 — static descriptor profiles and Settings registration correction

[Evidence](worklog/2026-12-09-b2a-descriptor-profile-and-settings-registration-correction.md). Exact ZIP/libX2/DlnaRenderer hashes verified. 100 named static descriptors, 15 raw policy triples, not proven classes. Actual SettingsAppItem::registerApp conditional construction exists but all29 aligned direct PLT calls pass nonzero last argument, skipping dynamic creation; onAction resolves actual xMBar demander. Correct previous producer interpretation, not exhaustive cross-module negative proof. Duplicate registrar relocations belong to distinct app/order interfaces. Next bounded external module producer search and legitimate admission, not arbitrary identity or descriptor. All16 routes retained, B03 pending; no code/CI/device/firmware/PCM changes.

## 2026-12-09 — external REL registration producer screen

[Evidence](worklog/2026-12-09-b2a-external-rel-registration-producer-screen.md). Exact accepted ZIP/4.bin/BIT17 and libX2 verified; all170 ARM32LE REL files screened. 818 aligned offset loads,256 after PC/SP/destination exclusions,88 nearby register branch candidates in28 modules; no proved ASM external producer, not exhaustive dataflow proof. Actual xMRA PARTY observer interface +0xd0/d4 collision resolved as smart-select observer attach/detach, volume/mute adjacent. A05 conditional preserved; next explicit own-context native integration comparison versus A01/A02 admission, not unbounded producer search. B03 pending, all16 routes retained; no source/CI/device/firmware/PCM changes.

## 2026-12-09 — integration comparison and native command-reply boundary

[Evidence/design](worklog/2026-12-09-b2a-integration-design-and-command-reply-boundary.md). Actual accepted ZIP/4.bin/BIT17 freshly verified and five extracted modules matched. Exact A01 terminal state5/6 reply calls without origin guard, same-target status write/reply, XIF Info reply and accepted host reply/menu-factor lower calls; same-app switch failure requests HOME without current-session guard in inspected branch. No runtime effect inferred. Preferred investigation design: explicit FunctionService-owned software-origin extension, not public API or selected executable seam; A02 complementary/alternative, A05 conditional. Preserve separate software completion/native IFCON reply and manual sovereignty, pre-HOME quiescence vs post-HOME retirement. Next minimum feasible native integration seam and arbitration; B03 passive discriminator preparation. All16 routes retained; B2-A/B2-B OPEN, C BLOCKED. No code/CI/device/firmware/PCM change.

## 2026-12-10 — native REL ABI build fixture and AudioIn kernel task observation

[Evidence](worklog/2026-12-10-b2-native-rel-abi-fixture-and-audioin-task-observation.md). Exact accepted ZIP/4.bin/BIT17 and six extracted modules verified; actual previous commit/refs/CI #31 read back. Loader-owned first interface word and compatibility symbol table format bounded. Original ARMv6 EABI5 inert build-only fixture tests2/2 PASS (default/compact layouts plus negative wrong machine); no ARM execution or legacy loader pass, no acquisition seam. B03 exact AUDINTask Thread name/entry -> osai ThreadProc -> kthread_create mapped; passive PID/start-time task retirement/restart candidate, not full release or production barrier. Next origin-aware service integration feasibility and passive discriminator design. All16 routes retained, B2-A/B2-B OPEN, C BLOCKED, 0261 reserved. No product firmware/device/PCM change or new receiver CI.

## 2026-12-10 — B03 task evidence oracle and legacy loader identity

[Evidence](worklog/2026-12-10-b2b-task-retirement-oracle-and-legacy-loader-identity.md). Exact accepted ZIP/rootfs and retained modules rehashed; exact ld/libc/libdl2.12.2 extracted locally and identified statically. Local x86_64 lacks ARM emulator; no legacy runtime execution. Exact inert REL fixture2/2 reproduced. New original B03 offline task identity/retirement/restart oracle7/7 PASS, actual host self stat parse only, exact Git blob matched. Five ordered complete observations and direct old-PID status require independent source/media/visibility evidence; no production barrier or physical release proof. Next A01 explicit native integration and separate legacy loader qualification; B03 passive capture design. All16 routes retained, no firmware/device/PCM change or CI dispatch.

## 2026-12-10 — B03 passive proc capture and controlled host lifecycle

[Evidence](worklog/2026-12-10-b2b-passive-proc-capture-host-lifecycle.md). Actual prior main and exact oracle read; new original host capture two enumeration passes, boot/PID/starttime/name and direct old-PID consistency. Unit tests16/16 PASS incl prior7; independent local controlled child lifecycle five consistent /proc samples and synthetic-phase oracle PASS. Not full visibility, actual PARTY retirement or production join. Local ARM emulator unavailable; bounded apt update DNS failure, no runtime result. Next A01 explicit native admission feasibility and separately scoped B03 target visibility/corroboration. No product code/CI/device/firmware/PCM change; all16 routes preserved.

## 2026-12-10 — A01 native disc/startup origin and LoadAsync correction

[Evidence](worklog/2026-12-10-b2a-native-disc-and-startup-origin-boundaries.md). Exact accepted ZIP/BIT17 and modules rehashed. Actual devicestate -> native timer3 -> DetectDisc pending tuple, SystemManager group2328/sub210 -> InitAppLaunch, startup-specific branches and shared IFCON terminal replies confirmed. Non-FUNCTION producers are contextual, not generic receiver admission. Correct earlier LoadAsync ordinary path: returns semaphore signal result, skips duplicate -2 assignment; GrowBuffer failure may still signal, ASC result still not readiness. A01 service-owned origin-aware design preferred but no feasible public seam proved; next compare practical extension source/ABI vs A02. B03 prepared host evidence retained, no gate closure. All16 routes preserved; no code/CI/device/firmware/PCM change.

## 2026-12-10 — A01 source/ABI feasibility and native restart boundary

[Evidence](worklog/2026-12-10-b2a-extension-source-feasibility-and-native-restart-boundary.md). Exact accepted ZIP/BIT17 and modules rehashed; complete290-entry repo tree and retained2725-path rootfs inventory bounded source filter finds no FunctionService C++ source/headers. Actual stock module97 named local SM/Rel FUNC entries, three own exports, no demonstrated supported admission. Native force startup One Touch Play context bound to actual app-control observer; active termination and startup submitted without local join. Separate observer branch reads current SYSCON status and requests app14 reconciliation, not source selection. A01 preferred but legitimate extension implementation blocked; assess available source/API materials, A02 own-context alternative, B03 passive physical discriminator prerequisites. No new tests/CI/firmware/device/PCM. All16 routes retained.

## 2026-12-10 — A02 PRML application inventory and RelSample reference

[Evidence](worklog/2026-12-10-b2a-prml-application-inventory-and-relsample-reference.md). Exact accepted ZIP/4.bin/BIT17 verified and relevant modules recovered read-only. Bounded Drive source/API search no qualified materials; actual FunctionService folder one binary. 364 PRML,92 App roots with native/name,74 static-name matches/18 unmatched; native RelSample module plus PRML and static ID92, XWndAppBase/XAppBase own lifecycle bound. Not evidence of dynamic registration or receiver authority. A01 source/ABI blocker retained; A02 targeted own-context pack/PRML/registration/admission requirements, separate passive discriminator if needed. All16 routes retained; no new test/CI/device/firmware/PCM.

## 2026-12-10 — A02 Packman PRML resolution and descriptor mapping

[Evidence](worklog/2026-12-10-b2a-packman-prml-resolution-and-descriptor-mapping.md). Exact accepted ZIP/4.bin/BIT17 and relevant modules verified. Actual native package callback, filesystem attach/exists/open and XML-to-PRML translator bound, model-specific load branch identified. Static100 guide paths ->80 physical candidate matches,76 App roots/74 matching names/2 PARTY settings name differences; not live resolution or app authority. A01 source blocker unchanged; targeted A02 identity discriminator only if useful, otherwise passive lifecycle preparation. All16 routes retained, no new test/CI/firmware/device/PCM.

## 2026-12-11 — shared Settings identity and six lifecycle dispatcher returns

[Evidence](worklog/2026-12-11-b2a-shared-settings-identity-and-lifecycle-dispatch-boundary.md). Exact accepted ZIP/4.bin/BIT17 and focused modules verified. Static100 descriptors/98 paths, only duplicate group IDs26/70/71 NetworkSettings path; actual shared module constructs own NetworkSettings name, no supported alias registration or runtime identity proof. All six ASC lifecycle dispatcher bodies overwrite callback return with1 after call; independent completion remains necessary. End bounded alias investigation without approved acquisition seam, retain all16 routes. Next concrete B03 read-only capture preflight/acceptance matrix, no device commands, separate authorization. Prior B1/B03 evidence scoped; no new tests/CI/firmware/device/PCM.

## 2026-12-11 — B03 passive observation preflight and target tools

[Evidence](worklog/2026-12-11-b2b-passive-observation-preflight-and-target-tools.md). Actual accepted ZIP/4.bin/BIT17 reverified; packaged BusyBox1.17.2 shell/cat/ls/md5sum and distinct ps extracted, corrected bdpprog MD5 4bfd85b7f649baa80e530af4610bac76 computed. [B03 plan](airplay/B03_PASSIVE_OBSERVATION_PLAN.md) P0 access-only preflight/P1 separate five-sample lifecycle authorization and interpretation matrix, not executed. Target access/visibility and collector behavior unproved; ordinary B1 stop remains AUDIO, shared task persistence inconclusive without corroboration. Next host transcript/ingest preparation. A01/A02 seam blocked; all16 routes retained; no new test/CI/firmware/device/PCM.

## 2026-12-11 — independent A01/A02 qualification and B03 native exit guard

[Evidence and decision](worklog/2026-12-11-dual-native-acquisition-qualification-and-b03-exit-guard.md). Operator directs independent qualification of both A01 and A02 where feasible, retaining A01 primary and all16 routes; compare separately, one product ownership path, unchanged gate criteria, no automatic fallback. Historical NOT.USE predates SW20; incomplete handoff plausible, not demonstrated exact cause. P0 pending; P1 held for qualified native exit/normal controls, no isolated CLI stop or SW20 recovery. Primary admission feasibility, parallel host transcript preparation. No new code/test/CI/firmware/device/PCM.

## 2026-12-11 — 0261 acceptance and future shared infrastructure

[Operator decision record](worklog/2026-12-11-0261-operator-acceptance-and-post-release-extensibility.md). D-031/032/033 accepted: complete 0261 plus real-use operator acceptance, then shared Core/API and selective runtime qualification before next protocols, deferred offline-first kernel research. Current B2 priority, all16 routes, physical authorization and prior evidence unchanged. No new technical test or gate closure.

## 2026-12-11 — B03 normalized capture ingest

[Evidence](worklog/2026-12-11-b03-normalized-capture-ingest-host-tests.md). Exact prior oracle reconstructed/hash matched. New normalized host JSON ingest 8 tests +7 existing oracle =15/15 PASS, local/GitHub blob match. No auto visibility/context or gate result. Raw normalization/provenance and target collector pending, P1 held. A01/A02 admission critical, D-031/032/033 deferred direction unchanged. No firmware/device/CI/PCM.

## 2026-12-11 — native X2 script interface boundary

[Evidence](worklog/2026-12-11-b2a-native-script-interface-boundary.md). Accepted ZIP/4.bin/BIT17 and modules reverified; xApp_InitScript stub, script-list bookkeeping, native attach and parser branch mapped. 92 App roots script0,170 ARM REL exact-name screen zero. No demonstrated scripting execution/receiver admission; JavaScriptCore pathname not a control bridge. A01/A02 still blocked, no new dependencies, all16 routes retained. No new tests/CI/device/firmware/PCM.

## 2026-12-11 — native declarative service load

[Evidence](worklog/2026-12-11-b2a-declarative-service-load-boundary.md). Accepted ZIP/4.bin/BIT17 and focused files verified; four stock main configurations declare ServiceActivator, actual framework Dll parser and ready14 loader/retention mapped. Hosting precedent separate from source authority, A01/A02 admission still blocked. No boot change, new route, runtime/test/CI/device/PCM. All16 preserved.

## 2026-12-11 — native service/application dependency comparison

[Evidence](worklog/2026-12-11-b2a-service-app-base-dependency-comparison.md). Actual retained four modules rehashed and disassembly/literals mapped; common XRelBase via XNodeBase and four app base dependencies bound. Generic InitDone0 not per-interface readiness, own ASM identity distinct from hosting. A01/A02 admission still blocked. Bounded hosting comparison complete, next reconsider distinct D-030 alternatives; no generic loader repeat. No new runtime/tests/CI/device/firmware/PCM. All16 preserved.

## 2026-12-11 — A03 parameter-buffer correction

[Evidence](worklog/2026-12-11-b2a-dlna-parameter-buffer-and-activation-boundary.md). Actual retained DlnaRenderer/libX2 hashes and disassembly checked; +0x32d is buffer byte0, not independent flag. Target request result ignored before base wrapper lifecycle completion. A04 prior ledgers reviewed only; no distinct receiver-owned admission. Explicit extension feasibility next, all16 preserved; no new test/CI/device/firmware/PCM.

## 2026-12-11 — Frank 14 close / Frank 15 resume readiness

[Migration receipt](worklog/2026-12-11-frank14-close-frank15-resume.md). Actual pre-migration main a19a8bd3cd02cd147ee3b7236a1fe566c8a1cb7b, historical refs and CI #31 five jobs rechecked, bounded local link check passed. Full cursor preserved immutably, live cursor compacted; no new tests/CI/firmware/physical action. A01/A02 explicit extension feasibility next, B03 P1 held. D-030/031/032/033 preserved, all16 routes, B2 open, C blocked, 0261 reserved. No chat export required.

## 2026-12-11 — Frank 15 original REL runtime probe and B03 batch guard

[Evidence](worklog/2026-12-11-frank15-rel-runtime-probe-and-b03-batch-guard.md). Actual remote refs and prior CI #31 reconciled. Exact three prior scripts recovered and rerun 17/17; new REL host dynamic-loading analogue 5/5 and B03 reviewed interval/provenance guard 5/5; combined 27/27 PASS, remote blobs match. No ARM legacy or Sony runtime proof, no admission seam, no raw capture normalization or physical evidence. P1 held; all16 routes, D-031/032/033 preserved. B2 open, C blocked, 0261 reserved. No firmware/CI/device/PCM.

## 2026-12-11 — isolated ARMv6 dynamic REL laboratory candidate

[Evidence](worklog/2026-12-11-frank15-armv6-dynamic-rel-lab.md). Exact existing reference kernel recipe reused, new original PID1 host syntax PASS and blob verified, separate public musl 1.2.6 dynamic loader candidate. CI run 48803386150 exact 8d45e6a6ebd5926f3a61cb6fa003e992292b4b3d in_progress, no ARM runtime result yet. Existing receiver CI/pins unchanged. Even scoped guest PASS would not prove Sony loader or acquisition. No device/PCM/firmware, all16 routes and D-031/032/033 preserved.

## 2026-12-11 — local-first reaffirmation and REL candidate result

[Evidence](worklog/2026-12-11-frank15-armv6-dynamic-rel-lab.md). Operator reaffirmed Frank14 local-first work and selective dependency-parallel CI. Actual prior export and current tools checked; QEMU unavailable, DNS failed, local reverse/build/host test tools available. Isolated CI 48803386150 failed at expected musl-gcc wrapper check after kernel and musl build/install, no dynamic guest boot. No rerun; preserve result, prioritize independent native B2 work and recover accepted inputs locally where possible. Prior five-job CI #31 remains PASS. D-023/024/029/030/031/032/033, all16 routes and physical gate status unchanged.

## 2026-12-11 — local native baseline recovery and actual glibc loader ABI

[Evidence](worklog/2026-12-11-frank15-local-native-baseline-and-loader-binding.md). Exact accepted 0260 ZIP recovered from Drive and independently verified SHA256/MD5; 4.bin/BIT17 and 2725 paths verified; eight focused Sony binaries and three glibc2.12.2 libraries recovered locally. Actual four GLIBC_2.4 and four GLIBC_PRIVATE import/export pairs matched 8/8 statically. Musl guest ancillary only; no execution/CI/firmware/physical change. Local-first native admission work resumes, all16 routes and D-031/032/033 retained, B2 open/C blocked.

## 2026-12-11 — operator clarification: autonomous local-first, not exclusive

Operator explicitly reaffirmed Frank14's independent productive methodology: local reverse/tests preferred for speed, not prohibition of Actions or necessary physical testing. Updated START_HERE, AGENTS, working agreement, continuity standard and live cursor to survive future chat migration. Use the fastest adequate evidence-producing method; dependency-aware parallel Actions as justified, physical proof when genuinely needed with separate authorization; keep useful independent work moving. No technical engineering, new CI, device/firmware action, new decision number or acceptance changes in this documentation-only batch. A01/A02 and B03 frontier, all16 routes and D-001–033 unchanged.

## 2026-12-11 — A02 static-policy consumer boundary refinement

[Evidence](worklog/2026-12-11-frank15-a02-static-policy-consumer-boundary.md). Exact accepted native files recovered locally again; previous policy mapping rechecked and refined: missing previous descriptor guarded, three target consumers without local null guard, system-manager registration allocation/insertion distinction. Six exact instruction assertions PASS; no execution or new admission route. A01 primary, A02 own identity and native origin pending, B03 unchanged; no CI, device or firmware change. All16 routes, D-001–033 preserved.

## 2026-12-14 — B03 framed raw evidence normalization

[Evidence](worklog/2026-12-14-frank15-b03-framed-raw-normalization.md). Exact accepted image recovered locally; bounded A02 recheck corroborated prior provenance ledger without new admission seam. Original B03RAW1 parser and canonical correspondence helper, 23/23 host tests PASS in 0.046s, exact remote blob matched. Existing batch guard integration and trusted adapter pending; independent context/visibility and physical holds unchanged. No new CI/device/firmware/PCM. All16 routes and decisions preserved.

## 2026-12-14 — B03 integrated correspondence and local adapter

[Evidence](worklog/2026-12-14-frank15-b03-integrated-correspondence-local-adapter.md). Exact batch preimage and three existing blobs verified, 28/28 baseline PASS. Batch guard now recomputes canonical raw correspondence; local adapter tests directory errno and actual local two-pass observation/controlled child. Combined 36/36 PASS in 0.081s; both remote blobs match local. Full lifecycle synthetic, no Sony collector/visibility or physical proof; P0/P1 held as before. Primary next dependency remains A01/A02 legitimate native origin, no new admission evidence. No CI/device/firmware/PCM. All16 routes and D-001–033 preserved.

## 2026-12-14 — A01 control-policy provenance

[Evidence](worklog/2026-12-14-frank15-a01-native-control-policy-provenance.md). Exact retained binaries/rootfs rehashed; prior availability getter confirmed and newly bound through native XIF client/server and actual shared-table/global-disable writer. Twelve static assertions PASS; initial file value not live state. Availability is not admission or session ownership. No control mutation, CI, device or firmware changes. Supported A01/A02 implementation seam remains blocker; next compare concrete feasible supported access/materials rather than generic scans. B03 scoped 36/36 retained, all16 routes and decisions unchanged.

## 2026-12-14 — supported extension and network contract screen

[Evidence](worklog/2026-12-14-frank15-supported-extension-and-network-contract-screen.md). Exact retained native files rehashed; public Sony BDV-E2100 family catalog names20 source packages including actual major legacy kernel/libc versions but no named FunctionService/X2 SDK; no archives downloaded or exact source/build claims. Actual32 XML/10 SCPDs/54 actions/37 distinct and five-token binary screen no explicit input API demonstrated. No BRAVIA API assumption, no keys, no borrowed identity. Concrete matrix records supported implementation gap, no new route or runtime proof. B03 scoped host results retained; all16 routes and D-001–033 unchanged. No CI/device/firmware/PCM.

## 2026-12-14 — FunctionService external lifetime boundary

[Evidence](worklog/2026-12-14-frank15-functionservice-external-lifetime-boundary.md). Actual accepted inputs rehashed. Previously known external destructor import bound to five static cleanup/destructor callsites; 537 regular ELF literal screen only importing module hit, no runtime resolution conclusion. Actual libX2 direct dlopen flags consistent with lazy loading. No executable admission seam; next architecture feasibility review supported extension versus original reverse-derived native implementation/narrow change, operator review before changing stock service. No generic scans, CI, device, firmware or PCM. All16 routes and D-001–033 preserved.

## 2026-12-14 — constructive implementation direct ABI matrix

[Evidence](worklog/2026-12-14-frank15-constructive-implementation-direct-abi-matrix.md). Exact native files and runtime libraries checked; direct 53-import matrix assertions PASS, 49/50 strong names/version matched, one strong destructor and two weak names unmatched. Three native feature/config providers in bdpprog, 27 in libX2; no runtime link or admission proof. Full service replacement high risk; narrow origin-aware native extension/change remains design review only. No stock edits, CI, target action, firmware or PCM; all16 routes and D-001–033 preserved.

## 2026-12-15 — origin-aware service extension boundary

[Evidence](worklog/2026-12-15-frank15-origin-aware-service-extension-boundary.md). Exact accepted image restored locally and verified. Eight direct branch groups/29 sites and 12 exact words matched. Native target indication precedes application request; same-target and terminal paths need distinct provenance, original hardware/menu/startup effects preserved. No supported insertion point or new runtime verdict. Recommend bounded non-deployable constructive architecture scope review; no stock module change, CI, physical action or PCM. All16 routes and D-001–033 unchanged.

## 2026-12-15 — operator clarifies existing native path priority

Operator does not authorize opening constructive A01 merely because previous searches have not found a suitable interface. Continue existing native path discovery; constructive alternative conditional on demonstrated absence, exhaustion of credible discovery possibilities, or demonstrated infeasibility of discovered path. Prior 49/50 strong import matches are bounded ABI evidence, not implementation completion. D-030 clarification, route registry and live cursor updated. No new route, technical test, stock modification, CI or device action; gates and all16 routes unchanged.

## 2026-12-15 — native special-data audio configuration boundary

[Evidence](worklog/2026-12-15-frank15-native-special-data-audio-config-boundary.md). Exact accepted native inputs restored, actual special-data event dispatch and downstream config_audio_set bound, sixteen audio configuration pairs; 14 static assertions PASS. This scoped path is not eligible acquisition, no mutation or native execution. Existing native A01/A02 discovery continues; D-030 constructive threshold not met. No CI, device, firmware or PCM; all16 routes and decisions retained.

## 2026-12-15 — native Gracenote device-origin startup

[Evidence](worklog/2026-12-15-frank15-native-gracenote-device-startup-origin.md). Retained exact native hashes verified; actual CAppControlCStubObserver feature/device/config path requests GracenoteExplorer through native ASM order. Target61 selector0 lacks ordinary source-change message, distinct from target14 selector253; 20/20 static assertions PASS, no runtime or admission proof. Next prioritize actual nonzero source-change producers. D-030 constructive threshold not met; no stock changes, CI, target operation or PCM. All16 routes and decisions preserved.

## 2026-12-15 — XMB-close source reconciliation

[Evidence](worklog/2026-12-15-frank15-xmb-close-source-reconciliation.md). Exact retained native hashes verified; actual XMB-close host producer and matching callback registration/XIF dispatch mapped, existing source cache selects conventional input or Bluetooth application. 23 nonzero descriptor records, 21 bounded direct host producer sites, 15 static assertions PASS. Existing cached source reconciliation is not independent selection; classify remaining actual producer contexts. Constructive alternative HELD; no stock change, CI, target action or PCM. All16 routes and decisions retained.

## 2026-12-15 — host app-change producer classification

[Evidence](worklog/2026-12-15-frank15-host-app-change-producer-classification.md). Exact retained native files rehashed; 21 bounded direct sites classified into eight groups, 30 observer entries decoded with six non-common-return cases, 8 exact instruction assertions PASS. OTP/resume actual context corrects nearest-symbol CLI mislabel. No independent AUDIO origin in scoped family, indirect/tag provenance not exhausted. Next examine actual function-command producer family, not app-change alone. Constructive alternative HELD; no stock change, CI, target or PCM. All16 routes and decisions preserved.

## 2026-12-15 — native factor-command ingress

[Evidence](worklog/2026-12-15-frank15-native-factor-command-ingress.md). Exact accepted image locally recovered and rehashed. Sole bounded direct factor-command producer is native IFCON receive callback, separate factor cache and conditional model3 driver ordering. XIF registration/consumer mapped; diagnostic SW20 uses separate state observer. 25 static assertions PASS, no runtime or independent desired-source admission. D-030 constructive alternative HELD, next targeted provenance discriminator or distinct producer; no stock change, CI, device or PCM. All16 routes and decisions retained.

## 2026-12-15 — native callback registration provenance

[Evidence](worklog/2026-12-15-frank15-native-callback-registration-provenance.md). Retained exact native/rootfs hashes verified. Actual IFCON registration and receive-slot pairing and hardware input-buffer provenance corroborated; registrar return masked by native dispatcher. Original cbagent kernel/userspace files extracted and generic transport boundaries identified, no end-to-end delivery proof. Separate test function not production admission. 30 static assertions PASS. Stop deeper driver scans, return to distinct native software-origin producers. Constructive alternative HELD under D-030, all16 routes and decisions preserved. No stock changes, CI, device action or PCM.

## 2026-12-15 — TV/AUDIO/BT trigger versus shared transition

[Evidence](worklog/2026-12-15-frank15-tv-audio-bt-trigger-transition-comparison.md). Operator observed automatic TV selection when powering LG OLED C2 (suspected HDMI-CEC), has not tested analog AUDIO, and welcomes pursuing differential native behavior to its conclusion. Do not assume factory automatic AUDIO trigger exists or require it for AirPlay. Compare authentic TV/CEC, BT/NFC where supported, and ordinary AUDIO paths; distinguish activation trigger, legitimate admission, shared transition and completion. If a capability is absent or infeasible, apply existing D-030 constructive threshold and design only what is missing, preserving native ownership and all gates. Native comparison rechecked actual bytes, 16 static assertions PASS; documentation and operator observation are separate evidence classes. No CI, device action, stock changes or new dependencies; all gates and routes unchanged.

## 2026-12-15 — CEC configuration versus source trigger

[Evidence](worklog/2026-12-15-frank15-cec-configuration-versus-source-trigger.md). Actual retained native host/X2/service files rehashed. Five bounded CEC notification producer sites and XIF settings-consumer dispatch mapped, 40/40 local static assertions PASS. Distinguish configuration from actual source admission; IFCON-origin hypothesis remains unproved. Next native BT startup comparison, return to TV with concrete evidence. Constructive alternative HELD. No stock edits, CI, device, PCM or firmware changes; all16 routes and decisions preserved.

## 2026-12-15 — BT versus AUDIO native playback comparison

[Evidence](worklog/2026-12-15-frank15-bt-audio-native-playback-comparison.md). Exact retained native/rootfs hashes verified and original BT player extracted locally. Actual BT OnInitGui/StubMgr/XIF/host preparation versus conventional input-player lifecycle, 28 static assertions PASS. Device presence not proof of connection; actual automatic BT selection not demonstrated. Next upstream genuine connection/source producer, not downstream playback. Constructive alternative HELD, no stock changes, CI, target action, purchase or PCM. All16 routes and decisions unchanged.

## 2026-12-16 — BT connection context and IFCON mode

[Evidence](worklog/2026-12-16-frank15-bt-connection-context-and-ifcon-mode.md). Exact accepted ZIP/BIT17 and six native files restored/rehashed. Actual A2DP callback registration and playback consumer bound, media-context26 gate, event7 connection success and event14 codec info, actual IFCON mode-notification driver dispatch. 38/38 static assertions PASS. Next actual source selection before BT startup, authentic NFC/IFCON or separately justified passive observation if material. No automatic source trigger proved, constructive alternative HELD; all16 routes and decisions preserved. No CI, target action, stock change, purchase or PCM.

## 2026-12-16 — NFC pairing versus source admission

[Evidence](worklog/2026-12-16-frank15-nfc-pairing-versus-source-admission.md). Exact accepted image revalidated; two NFC message branches mapped to pairing, one with BT context check, other without same local test. 27 static assertions PASS after correcting log trailing whitespace expectation; separate power-on CEC labels decoded. Original NFC producer unresolved; do not treat pairing as source selection. Next concrete original producer evidence or separately justified passive normal-use observation. Constructive alternative HELD; no stock changes, CI, device action, purchase or PCM. All16 routes and decisions preserved.

## 2026-12-16 — Common admission dispatch
[Evidence](worklog/2026-12-16-frank15-common-admission-dispatch.md): complete 67-entry command partition, TV4/AUDIO9/BT14 share direct admission permission branch; pending target/type/factor and menu queue distinct. 76/76 static assertions PASS. No new external origin. Next authentic producer or separately justified passive ordinary-use observation; avoid peripheral repetition. D-030 held, no target/CI/stock changes.


## 2026-12-16 — Original NFC producer bound
[Evidence](worklog/2026-12-16-frank15-nfc-original-producer.md). Exact accepted ZIP/rootfs and six native files recovered/rehashed. Actual ACFG IFCON event91 -> playback outer1/inner15:22 -> native pairing; corrected prior screening domain. Actual driver registration/receive slot identity and model3 factor/function-before-setting order; no real co-occurrence or runtime acquisition proof. 71/71 static assertions PASS. Next distinct native notification conditions or separately justified passive observation. D-030 held; no stock changes, CI, physical action, PCM; all16 routes and gates unchanged.

## 2026-12-16 — Native notification predicates and HDMI status boundary
[Evidence](worklog/2026-12-16-frank15-native-notification-predicates-hdmi.md). Exact retained native inputs rehashed; prior71 checks rerun, 104/104 static and 16/16 abstract comparisons PASS. Separate native factor/command/state/NFC conditions, original state78, HDMI67 queue group17 and constant-zero model-H guard. No independent acquisition or live co-occurrence; no stock edits, CI, target action or PCM. Next distinct software-origin candidate or separately justified passive observation. Operator expressly defers cursor compaction. All16 routes, D-001–033, B2/C and firmware state unchanged.

## 2026-12-16 — Native resume tag producer audit
[Evidence](worklog/2026-12-16-frank15-native-resume-tag-producer-audit.md). Prior Dec7 AMB/PSESONY transfer revalidated, new complete bounded 10-direct parameterized caller classification (8 PSESONY/2 BROWSER), tag writer/clear and accessor comparison, six plain source-adjacent resume destinations resolved. 84/84 static assertions PASS. No independent desired-source admission or physical failure. Next distinct legitimate native source request or separately justified passive ordinary-use observation; no repeated generic scans. All16 routes, D-001–033 and gates unchanged; no CI/stock/target/PCM. Full handoff maintained.

## 2026-12-22 — Accepted inputs restored on a reset host; A01 passive observation plan

[Evidence](worklog/2026-12-22-frank15-accepted-inputs-restoration-and-passive-source-observation-plan.md). New workstation: accepted 0260 native inputs restored by member hash (the four updater members were found locally; the Drive ZIP itself was not downloaded because it requires Google sign-in), 4.bin `bf5cade6…`, rootfs `5bddc546…` (2725 non-directory entries), bdpprog `2ce4ba87…`, and the four X2 modules matching the 2026-12-16 ledger. Local chain rebuilt with CPython 3.12 (uv) plus pyelftools/capstone instead of LLVM-19/readelf: method deviation recorded, identical result on the overlap. Re-derivation only: the 67-entry partition of `DetectFunctionCommandWithFactor` 0x2f64 = 9 admit / 4 menu / 54 default. Repository host tests 56 PASS; four modules untestable here for host reasons only (no `os.O_DIRECTORY`, `/proc` or C compiler). No new origin, no new interface, no gate changed. Next boundary written as a NOT AUTHORIZED plan: [A01 passive source-trigger observation](airplay/A01_PASSIVE_SOURCE_TRIGGER_PLAN.md) — host software-origin request versus IFCON/syscon command acknowledged by the host, with manual AUDIO as the control. D-030 HELD, all16 routes, B2 OPEN, C BLOCKED, 0260 intact, 0261 reserved; no CI, physical action or PCM.

## 2026-12-22 — A01 static batch: transition funnel, plSMgrSTAR XIF service, PartyStartStop module

[Evidence](worklog/2026-12-22-frank15-transition-request-funnel-and-party-startstop-module.md). New structural result from the accepted libX2.so: the software-origin application/function transition is a single funnel (ExecuteFunctionChangeRequest ← CheckPermission; TransactionCommit ← TransactionCreate/CheckPrevApplication; PostFunctionChangeRequest only from inside ExecuteFunctionChangeRequest). bdpprog exports the XIF server sXIF_SStubplSMgrSTAR exposing RequestStartUpApp/TerminateApp/CompleteAppStateChange/IsAppStateChangePossible/GetActiveAppEntryId, but the literal plSMgrSTAR occurs only in bdpprog and libX2.so across the 2667-file rootfs — no .rel client, so it is a bounded negative, not a path. 87/170 .rel reference RequestStartUpApp via XAppBase. New candidate family never analysed before: PartyStartStop.rel (app 72, profile (0,0,0)) is the native Sony PARTY start/stop UI with CPartyMWIF StartSinger/StopSinger/StopListener over xParty. No route added, no gate changed, no CI, no physical action or PCM; D-030 HELD, all16 routes, B2 OPEN, C BLOCKED, 0260 intact, 0261 reserved.

## 2026-12-22 — xParty service does not touch the source transaction

[Evidence](worklog/2026-12-22-frank15-xparty-service-does-not-touch-source-transaction.md). The candidate family opened in the previous batch is closed as a bounded negative: CPartyMWIF is a thin vtable wrapper over the XIF server sXIF_SStubParty and the bdpprog Party class; its 12 direct edges into source/IFCON-named symbols are all power/standby/mute plus app resume and two XMB menu callbacks, with no entry into pb_funcSwitch_*, info_function_of_syscon_set, d_ifcon_set_function_syscon or ExecuteFunctionChangeRequest. pbk_party_singer_start/pbk_party_stop are XIF service-side entries with no internal caller. Native PARTY start/stop is downstream of source selection, not an acquisition origin; do not use it as a source-switch primitive. No route or gate change, no CI, no physical action or PCM.

## 2026-12-22 — CheckPermission/StartNewRequest are vtable slots

[Evidence](worklog/2026-12-22-frank15-transition-controller-vtable-slot-resolution.md). The transition controller vtable (symbol 0x47b028, address point 0x47b030) is zero in the file and populated by .rel.dyn R_ARM entries; resolving them maps every slot, including StartNewRequest +0x3c and CheckPermission +0x40, corroborated by CheckPermission own vtable calls (+0x44 InactivateApplication, +0x68 EndCurrentRequest). This explains the absent direct callers and confirms there is no second entry into the funnel: A01 must arrive via RequestStartUpApp/RequestTerminateApp from a registered application interface (A02/A03 shape). No route or gate change, no CI, no physical action, no PCM.

## 2026-12-22 — `--requestor` producer inventory

[Evidence](worklog/2026-12-22-frank15-requestor-option-producer-inventory.md). Producer-side screen completing the 2026-12-07 consumer-side requestor-policy ledger: 9 files in the accepted rootfs carry the requestor literal, with PseudoWebBrowser hardcoding `--requestor 0` and the rest formatting `%d` from their own request context (app_type, base_url, media_pos, trackNumber, boot_type, device_type, url_type, C4TargetApp, vup_type). The category is a formatted argument under the requester control and the target descriptor +0x164 policy gate, not an identity. No new admission surface, no route or gate change, no CI, no physical action, no PCM.

## 2026-12-22 — native AUDIO request producer chain closed

[Evidence](worklog/2026-12-22-frank15-native-audio-request-producer-chain-closed.md). FunctionServiceRel::ReqStartDefaultApp (0x5f10) is the single producer of the AUDIO request, with constant requestor 4 and target 14 in the status 9 branch (0x60cc), and only FunctionServiceSM::UpdateMainState calls it. The local chain IFCON command -> DetectFunctionCommandWithFactor -> UpdateMainState -> ReqStartDefaultApp -> SystemManager -> CheckPermission -> TransactionCreate -> ExecuteFunctionChangeRequest is now closed end to end from the accepted binaries; the requestor value is hardcoded and cannot be influenced by a caller. No route or gate change, no CI, no physical action, no PCM.

## 2026-12-22 — pending target writers fully enumerated

[Evidence](worklog/2026-12-22-frank15-pending-target-writers-complete-enumeration.md). Complete enumeration of stores to the FunctionServiceSM pending target/type/factor: Init, ctor, DetectDisc, UpdateMainState (two sites), InitAppLaunch (called from SystemManagerReadyStateMessageHandler), Exec_exec_menu (UpdateMenuState) and DetectFunctionCommandWithFactor (0x3144, the only externally driven writer). No hidden software-origin writer; the IFCON function command remains the only external driver. No route or gate change, no CI, no physical action, no PCM.

## 2026-12-22 — operator clarification: manual source selection, session-end rule

[Evidence](worklog/2026-12-22-frank15-operator-clarification-manual-source-selection-and-session-end.md). Operator stated that changing output on the Frank is always manual (FUNCTION key) and that the only automatic selection is TV through HDMI-CEC; therefore AirPlay never selects AUDIO natively and the user selects AUDIO manually, keeping the Frank originality. This closes the acquisition question at device level and confirms the static exhaustion (IFCON as the only externally driven writer; host HDMI forwarder dead under the model-H predicate). D-013 superseded; D-016 row withdrawn; Gate B2-A closed by policy; all 16 routes retained as history; constructive alternative moot. Session-end matrix confirmed: clean TEARDOWN -> cleanup + HOME; pause -> stays AUDIO without HOME; abrupt loss -> HOME only after the 60 s session_timeout; manual override wins; reconnect inside the window reuses AUDIO. Next: B2-B native teardown, then Gate C. No firmware, CI, physical action or PCM.

## 2026-12-22 — B2-B: native stop+HOME helper mapped

[Evidence](worklog/2026-12-22-frank15-b2b-native-teardown-common-helper-map.md). Started B2-B after B2-A closure by policy: pb_send_msg_and_resume_home (0x592b64) is the common native stop+resume-HOME helper with ~50 direct callers including the AUDIO notify-default chain (pb_notify_proc -> pb_aud_notify_proc -> pb_aud_notify_default_proc -> pb_aud_pb_notify_default_proc, two call sites) and pb_party_stop (0x5815c4, single unnamed caller 0x58c5e8). The CLI stop path never calls it, which explains the NOT.USE/HOME-blocked limbo. Open: whether PARTY media 29 end reaches a call site. No physical action, no PCM, no CI, no gate change.

## 2026-12-22 — B2-B: party-stop message id 16 decoded from the jump table

[Evidence](worklog/2026-12-22-frank15-b2b-native-teardown-common-helper-map.md) addendum 3. The playback dispatcher (0x58c114) switches on message id through a 46-entry jump table at 0x58c194: index 16 selects pb_party_stop (stop + resume HOME), index 22 selects pb_party_stop_internal (limbo), index 15 pb_party_singer_start. Control: the CLI sender pb_party_send_stop_internal_msg transmits 0x16, matching the limbo index. The emitter of message 16 is not yet identified (only one c_app_send_msg candidate with immediate 0x10, in a_cfg_monitor_scom_nfy, unconfirmed). No physical action, no PCM, no CI, no gate change.

## 2026-12-22 — B2-B: message 16 emitter found (xParty service path)

[Evidence](worklog/2026-12-22-frank15-b2b-message16-emitter-found-xparty-service.md). pbk_party_stop (0x5831b4) sends playback message 16 (computed as 1+0xf, which is why the literal scan missed it) on the playback handle global 0x18e3a38. Its only callers are pb_osc_item_stop_select (on-screen stop item) and CParty::pbk_party_stop (the xParty XIF service handler). The native stop + resume HOME is therefore reachable from the served xParty method used by the native PARTY UI, unlike the CLI path that sends message 22 and leaves the limbo. Open: method mapping and legitimacy of an AirPlay-side XIF client. No physical action, no PCM, no CI, no gate change.

## 2026-12-22 — D-034: 0261 adds the product CLI command for the native state-0 stop

[Decision](../airplay/DECISIONS.md#d-034). Operator accepted option B for the backend teardown transit: one new CLI command in the 0261 payload (party_stop_native) whose handler calls the existing native pbk_party_stop(0) -> message 16 -> pb_party_stop -> pb_send_msg_and_resume_home. Same line as the accepted stock changes (root telnet, quiet UART, selective usb_print/CLI TX, FRANK_OMNI ACL). CLI party_stop (message 22) stays B1-only. Acceptance: minimal auditable patch, B2-B physical validation, 0260 untouched, 0261 reserved.
