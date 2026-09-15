# 2026-09-14 — PARTY CLI stop playback limbo and Gate B2 source-control correction

**Status:** PHYSICAL + STATIC CORRECTION / CANONICAL  
**Physical baseline:** accepted corrected M16.R.0260 FRANK_OMNI  
**Scope:** clarify B1 stop semantics; close false B2-A source-switch candidates; preserve native HOME path

## 1. Operator observation that exposed the issue

After the zero-PCM PARTY lifecycle work, the operator observed an abnormal control state before the latest B2-A test:

```text
HOME button would not return to Sony HOME/XMB
FUNCTION could cycle inputs
screen and front-panel input normally followed manual FUNCTION changes
but the front panel also produced NOT.USE during this state
```

After executing:

```text
func_sw20_input_switch 5
```

the abnormal behavior cleared:

```text
FUNCTION worked normally
NOT.USE disappeared
HOME became available again
```

This observation is important because it separates **internal PARTY lifecycle state** from **application/UI ownership state**.

## 2. B1 remains valid, but its scope is narrower than initially implied

Gate B1 physically and statically proved the internal PARTY sequence:

```text
IDLE -> LISTENER -> IDLE
```

and proved native media-29 UI entry/cleanup with zero PCM.

That result remains accepted and CLOSED.

However, the CLI command used for laboratory stop:

```text
party_stop
```

must not be interpreted as a complete product-level disconnect/HOME return.

Static reverse of the CLI path:

```text
_playback_cli_party_stop @ 0x0058D328
 -> pb_party_send_stop_internal_msg()

pb_party_send_stop_internal_msg @ 0x005814C0
 -> sends PARTY internal stop application message 22

pb_party_stop_internal @ 0x005814EC
 -> stop timer
 -> stop media playback
 -> hide PARTY widgets
 -> hide PARTY ID3 information
 -> PARTY internal teardown
 -> a_amb_pause_app("playback")
```

The decisive point is the tail:

```text
a_amb_pause_app("playback")
```

There is **no PSESONY/HOME resume in this CLI stop path**.

Therefore the B1 CLI harness can legitimately leave:

```text
PARTY internal state     IDLE
PARTY widgets            hidden
selected source          unchanged
playback application     paused / still part of ownership transition
PSESONY HOME             not explicitly resumed
```

This explains why an apparently clean PARTY stop can coexist with HOME/remote behavior that feels "stuck".

## 3. Physical evidence: SW20 changed playback/UI but not the real function

Latest capture:

```text
file    saida(20260915-025056)
size    679
MD5     cc9ead8776d785dc3f9e4c6db100f895
SHA256  5ac7b079ec4da7e5eed8c2568891bae2008293819f7b1929c8f093393ba3913d
```

CLI evidence:

```text
Command.psesony>func_sw20_input_switch 5
...
Command>setreg_rw r FUNCTION_OF_SYSCON
FUNCTION_OF_SYSCON: 0x04
```

Operator physical observation:

```text
TV screen changed to an AUDIO presentation
Frank front-panel display still showed input TV
FUNCTION_OF_SYSCON remained 0x04 / TV
```

Thus:

```text
func_sw20_input_switch 5
  -> native AudioIn/playback/UI transition      PHYSICAL YES
  -> actual system function TV -> AUDIO         NO
  -> front-panel selected source TV -> AUDIO    NO
```

It is not an accepted source-switch primitive.

## 4. Why SW20 likely cleared the abnormal key/UI state

Static `func_sw20_input_start()` does substantially more than a target-function write:

```text
pb_set_playback_status(5)
construct native input/play-target parameters
pb_sema_lock(...)
pb_hm_play_target_msg_proc(...)
pb_sema_unlock(...)
```

It re-enters a normal Sony AudioIn playback path.

Combined with the prior finding that CLI `party_stop` ends with `a_amb_pause_app("playback")` and does not resume PSESONY, the following interpretation is strongly supported:

```text
B1 lab PARTY stop
 -> internal PARTY state correctly returns IDLE
 -> playback app is paused without full HOME resume
 -> key/UI ownership may remain in an incomplete transition state

func_sw20_input_switch 5
 -> starts a normal AudioIn/playback target
 -> re-synchronizes playback/UI/key ownership
 -> abnormal NOT.USE / HOME-blocked condition clears
```

Classification of the last arrow is **strongly supported interpretation**, not a directly read internal flag.

## 5. Product teardown rule corrected

The AirPlay product implementation must **not** use:

```text
party_stop
 -> separate guessed HOME operation
```

The accepted native product teardown remains the single Sony HOME-return path already reversed from the real PARTY HOME handler:

```text
pb_party_normal_key_proc
 -> pb_send_msg_and_resume_home(29, 0, 8, 0, 1)
 -> pbk_home_start(...)
 -> native PARTY stop/cleanup
 -> a_amb_resume_app_with_para("PSESONY", ...)
```

This combines teardown and HOME application resume under Sony's own ownership/state machine.

## 6. Gate B2-A source-switch candidate status

Two candidates are now closed as insufficient for true source activation:

```text
func_switch 9
  target-function write only
  TV remains TV / FUNCTION_OF_SYSCON 0x04
  PHYSICAL FAIL / CLOSED

func_sw20_input_switch 5
  playback/UI AudioIn transition
  screen may show AUDIO while system remains TV / 0x04
  PHYSICAL FAIL AS SOURCE SWITCH / CLOSED
```

Do not combine either with direct `d_ifcon_set_function_syscon(9)` or registry writes merely to force a PASS.

## 7. Next source-control reverse target

The next work is static only until a complete Sony-native source transition protocol is resolved.

Current relevant areas:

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

Physical CLI strings also expose an IFCON function-command protocol surface:

```text
func_type
func_menu
func_menu_status
funcCmdReply
```

The working hypothesis is now that normal FUNCTION changes are an **IFCON command/reply/state-machine transaction**, not one numeric setter.

No further B2-A physical command should be executed until that protocol is sufficiently reversed to provide one new discriminant.

## 8. Gate status after correction

```text
Gate B1 internal PARTY lifecycle       PHYSICAL PASS / CLOSED
B1 CLI stop as full product teardown   REJECTED interpretation
Native PARTY UI                        STATIC + PHYSICAL PASS
B2-A func_switch 9                     PHYSICAL FAIL / CLOSED
B2-A func_sw20_input_switch 5          PHYSICAL FAIL AS SOURCE SWITCH / CLOSED
B2-B native HOME-return primitive      STATIC PASS / PHYSICAL PENDING
Gate C                                 BLOCKED
```
