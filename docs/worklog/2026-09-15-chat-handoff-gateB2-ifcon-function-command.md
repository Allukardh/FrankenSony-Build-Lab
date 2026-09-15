# 2026-09-15 — Chat handoff: Gate B2 IFCON FunctionCommand transaction

**Status:** CANONICAL CONTINUATION CHECKPOINT  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Active gate:** B2 — automatic real AUDIO(9) activation + native HOME teardown, zero PCM  
**Immediate rule:** **DO NOT issue another physical source-switch command until the IFCON FunctionCommand/reply transaction is statically resolved well enough to provide a new discriminant.**

## 1. Why this handoff exists

This file is the exact continuation point for the next chat. Do not reconstruct the project from old transcripts first. Read in this order:

```text
README.md
docs/CANONICAL_STATE.md
docs/FRANK_CONTINUITY_LOG.md
this file
```

`docs/FRANK_CONTINUITY_LOG.md` is the permanent incremental history of how the project reached the current state; this handoff remains the exact point where the active chat stopped.

Then consult the detailed worklogs referenced below only as needed.

GitHub `main` remains authoritative. Google Drive remains archive / large-binary bridge.

## 2. Closed/accepted state before Gate B2 continuation

```text
M16.R.0260 FRANK_OMNI baseline          PHYSICAL PASS / CLOSED
Gate A source identity                  PHYSICAL PASS / CLOSED
Gate B1 internal PARTY lifecycle        PHYSICAL PASS / CLOSED
Native PARTY media-29 UI                STATIC + PHYSICAL PASS
Auto Standby architecture               CLOSED / native PARTY policy
Gate C PCM                              BLOCKED
```

Accepted source identities:

```text
FUNCTION_OF_SYSCON
TV    = 0x04
AUDIO = 0x09
```

Accepted native AirPlay ingress:

```text
AirPlay/Shairport PCM
 -> PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

No PCM has been sent through PARTY in Gates B1/B2.

## 3. Gate B1 remains valid, with a crucial scope correction

B1 physically proved the internal PARTY state sequence:

```text
IDLE -> LISTENER -> IDLE
```

and native PARTY UI entry/cleanup while AUDIO remained selected.

However, later reverse + physical behavior proved that CLI `party_stop` is **not** a complete product-level teardown:

```text
_playback_cli_party_stop
 -> pb_party_send_stop_internal_msg
 -> pb_party_stop_internal
 -> stop media / hide PARTY UI / internal cleanup
 -> a_amb_pause_app("playback")
```

There is no `PSESONY` resume in that CLI path.

After laboratory B1 testing, the operator observed an abnormal control state:

```text
HOME would not return to Sony HOME
FUNCTION could cycle inputs
front display sometimes reported NOT.USE
```

Interpretation supported by static + physical evidence:

```text
PARTY internal state was already IDLE
but playback/PSESONY ownership had not completed the HOME handoff
```

Therefore:

```text
B1 internal lifecycle                      PASS / CLOSED
CLI party_stop as product disconnect       REJECTED
```

Do not reopen B1 because of this distinction.

## 4. Gate B2-A — route 1 CLOSED: target-only setter

Correct CLI tree physically proved:

```text
root -> psesony
```

Entry:

```text
func_switch(func): function_switch [type]
```

Static handler:

```text
func_switch 9
 -> a_atoi(argv[1])
 -> d_ifcon_set_target_function(9)
```

Physical result from TV:

```text
initial FUNCTION_OF_SYSCON     0x04 / TV
func_switch 9                  accepted silently
screen/source                  stayed TV
final FUNCTION_OF_SYSCON       0x04 / TV
```

Conclusion:

```text
TARGET_FUNCTION alone != complete Sony source transition
func_switch 9 = PHYSICAL FAIL / ROUTE CLOSED
```

Do not retry and do not supplement with a direct SYSCON write.

## 5. Gate B2-A — route 2 CLOSED: Function Switch 2.0 AudioIn/playback

Same physical `psesony` table contains:

```text
func_sw20_input_switch: func_sw20_input_switch [InputFunction]
```

Static map decoded from Sony binary:

```text
InputFunction 0 -> FunctionStatus 4 = TV
InputFunction 2 -> FunctionStatus 6 = HDMI1
InputFunction 3 -> FunctionStatus 7 = HDMI2
InputFunction 5 -> FunctionStatus 9 = AUDIO
```

The stronger candidate tested was:

```text
func_sw20_input_switch 5
```

Accepted capture:

```text
file    saida(20260915-025056)
size    679
MD5     cc9ead8776d785dc3f9e4c6db100f895
SHA256  5ac7b079ec4da7e5eed8c2568891bae2008293819f7b1929c8f093393ba3913d
```

Physical result:

```text
command accepted
TV screen changed to an AUDIO presentation
front-panel selected input remained TV
FUNCTION_OF_SYSCON remained 0x04 / TV
```

Therefore the command starts/re-enters an AudioIn/playback/UI path but does **not** perform the real source transition:

```text
SW20 playback/UI AUDIO presentation         YES
SW20 front-panel function transition        NO
SW20 FunctionStatus transition              NO
SW20 as real source-switch route            PHYSICAL FAIL / CLOSED
```

Important physical side observation: after this command, the earlier abnormal HOME/NOT.USE condition disappeared. FUNCTION input cycling and HOME behavior returned to normal. This strongly supports the interpretation that SW20 re-entered a normal playback target and re-synchronized application/UI/key ownership, but this is an interpretation, not a named internal flag proved directly.

Do not resurrect SW20 as the real source-switch solution.

## 6. Gate B2-B — native HOME/product teardown is statically resolved

The Sony PARTY key path contains the native HOME behavior:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

Product meaning:

```text
active PARTY owned by AirPlay
 -> native PARTY cleanup
 -> playback relinquishes ownership
 -> PSESONY HOME resumes
```

This is the accepted teardown architecture. Do not implement product disconnect as `party_stop` followed by a guessed second HOME action.

Physical B2-B validation remains pending. It should be performed only after B2-A real source activation is understood well enough that the test begins from a clean, intentional state.

The underlying function may remain AUDIO(9) while HOME/XMB resumes; HOME is an application/UI return, not necessarily another FunctionStatus.

## 7. NEXT ENGINEERING TASK — finish the real IFCON FUNCTION transaction

No new physical source-switch command should be issued yet.

Reverse the end-to-end path used by the **normal physical/remote FUNCTION behavior**, explicitly separating:

```text
1. FunctionCommand generation / acquisition
2. host-side command callback/dispatch
3. FunctionCommand -> target FunctionStatus mapping
4. playback/UI transition request
5. command reply / accept-reject semantics
6. effective SYSCON FunctionStatus commit
7. VFD/front-panel update
8. function-changed callbacks / final UI synchronization
```

Relevant static surface already identified:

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

Also trace the surrounding protocol/state concepts:

```text
FunctionCommand
FunctionStatus
FunctionFactor
funcCmdReply
func_type
func_menu
func_menu_status
```

Known reply semantics discovered so far:

```text
0 = Invalid
1 = Syscon Success
2 = Syscon reject the command
3 = Syscon fail change own Function for some reason
```

### Critical question to resolve

Determine whether a **host/software-initiated Sony-native request API** exists that drives the same full transaction as normal FUNCTION selection, or whether the flow is fundamentally initiated by a FunctionCommand from IFCON/SYSCON and then acknowledged by the host.

Do not mistake any of these partial primitives for the whole transaction:

```text
d_ifcon_set_target_function(...)
func_sw20_input_start(...)
d_ifcon_set_function_syscon(...)
```

A direct `d_ifcon_set_function_syscon()` may be one legitimate stage of the normal transaction, but it must not be promoted to the product solution until its real call context/order is proved.

## 8. Required next physical discriminant

Only after the transaction is statically coherent should another physical B2-A test be proposed.

A real PASS must make all three independent observations agree:

```text
TV / 0x04
  -> new Sony-native full source-switch primitive
  -> TV screen changes normally to AUDIO presentation
  -> front-panel/VFD selected input becomes AUDIO
  -> FUNCTION_OF_SYSCON becomes 0x09
```

Acceptance matrix:

```text
TV UI -> AUDIO UI                 REQUIRED
front panel TV -> AUDIO           REQUIRED
FUNCTION_OF_SYSCON 0x04 -> 0x09  REQUIRED
normal HOME/FUNCTION controls     REQUIRED
no NOT.USE limbo                  REQUIRED
no PARTY start                    REQUIRED
no PCM                            REQUIRED
```

If only the UI changes, it is not a source switch. If only the registry changes, it is not enough. If VFD/UI/registry disagree, stop and reverse again.

## 9. Physical state at chat handoff

After the SW20 experiment, the operator reported that Frank's ordinary controls were responsive again:

```text
FUNCTION input cycling works normally
NOT.USE condition disappeared
HOME can be reached again
```

Do not assume a specific currently selected FunctionStatus from this report; the important canonical fact is that the abnormal post-laboratory ownership state is no longer observed.

Preserve this normal state. Do not issue another experimental function command before the static IFCON transaction reverse is complete.

## 10. Detailed records to consult if needed

Permanent history first:

```text
docs/FRANK_CONTINUITY_LOG.md
```

Then detailed evidence only as needed:

```text
docs/worklog/2026-09-14-gateB1-lifecycle-physical-acceptance.md
docs/worklog/2026-09-14-gateB2-native-source-home-static-preflight.md
docs/worklog/2026-09-14-gateB2-audio-target-only-fail-sw20-next.md
docs/worklog/2026-09-14-party-stop-playback-limbo-and-b2-source-control.md
```

Do not repeat closed probes merely to recreate context.

## 11. Documentation continuity rule

For every meaningful new result from this point onward:

```text
detailed worklog/evidence
 -> CANONICAL_STATE if current truth changed
 -> FRANK_CONTINUITY_LOG
 -> DECISIONS if a durable decision changed
 -> handoff if the continuation checkpoint changed
 -> README/ROADMAP/EVIDENCE_INDEX when navigation/status changed
```

Continuity-log entries must separate observed facts, static proof, interpretation, decision and next discriminant when those categories apply.

## 12. Version/gate status

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after B2/C close

Gate A   CLOSED / PHYSICAL PASS
Gate B1  CLOSED / PHYSICAL PASS (internal PARTY lifecycle)
Gate B2  ACTIVE
Gate C   BLOCKED
```

**Exact continuation point:** reverse `FunctionCommand -> host processing -> reply -> FunctionStatus commit` until the normal Sony FUNCTION transaction is understood well enough to produce a new, single physical discriminant. Do not touch PCM or issue another source-switch probe before that point.
